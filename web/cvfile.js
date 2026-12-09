"use strict";
// ---------------------------------------------------------------------------
// Reads a CV file into plain text, entirely inside this browser.
//
// Safety model (the file is never uploaded anywhere):
//   * Only these kinds are accepted, checked by their first bytes ("magic numbers"), not by the name:
//     PDF, Word .docx, PNG, JPEG, WebP, and plain text (.txt, .md, .tex).
//   * Size limit: 10 MB. Text output is capped at 60 000 characters.
//   * Parsers are pinned copies served from this same site (web/vendor/), no third-party CDN.
//   * pdf.js runs with isEvalSupported = false; Word is converted to HTML by mammoth and read with
//     DOMParser (inert: scripts never run, images are dropped); the result is only ever put in a
//     <textarea>.value, never in innerHTML.
//   * The Content-Security-Policy in vercel.json blocks any script or connection to another origin.
// ---------------------------------------------------------------------------
const CVFile = (() => {
  const MAX_BYTES = 10 * 1024 * 1024;
  const MAX_CHARS = 60000;
  const TEXT_EXT = /\.(txt|md|markdown|tex)$/i;

  function sniff(bytes, name) {
    const b = (i) => bytes[i];
    const ascii = (from, len) => String.fromCharCode(...bytes.slice(from, from + len));
    if (ascii(0, 5) === "%PDF-") return "pdf";
    if (b(0) === 0x50 && b(1) === 0x4b && b(2) === 0x03 && b(3) === 0x04) return /\.docx$/i.test(name) ? "docx" : "zip";
    if (b(0) === 0x89 && ascii(1, 3) === "PNG") return "image";
    if (b(0) === 0xff && b(1) === 0xd8 && b(2) === 0xff) return "image";
    if (ascii(0, 4) === "RIFF" && ascii(8, 4) === "WEBP") return "image";
    if (b(0) === 0xd0 && b(1) === 0xcf && b(2) === 0x11 && b(3) === 0xe0) return "doc"; // old binary Word
    if (TEXT_EXT.test(name) && !bytes.slice(0, 4096).includes(0)) return "text";
    return "unknown";
  }

  // Rebuilds lines from pdf.js text items (grouped by their vertical position).
  async function readPdf(buf) {
    const pdfjs = await import("./vendor/pdf.min.mjs");
    pdfjs.GlobalWorkerOptions.workerSrc = "vendor/pdf.worker.min.mjs";
    const task = pdfjs.getDocument({ data: buf, isEvalSupported: false, disableFontFace: true, enableXfa: false,
      standardFontDataUrl: new URL("vendor/pdf-standard-fonts/", location.href).href });
    const doc = await task.promise;
    const out = [];
    for (let p = 1; p <= Math.min(doc.numPages, 15); p++) {
      const content = await (await doc.getPage(p)).getTextContent();
      let line = "", lastY = null;
      for (const it of content.items) {
        if (typeof it.str !== "string") continue;
        const y = Math.round(it.transform[5]);
        if (lastY !== null && Math.abs(y - lastY) > 2) { out.push(line); line = ""; }
        line += (line && it.str && !line.endsWith(" ") && !it.str.startsWith(" ") ? " " : "") + it.str;
        lastY = y;
        if (it.hasEOL) { out.push(line); line = ""; lastY = null; }
      }
      if (line) out.push(line);
      out.push("");
    }
    await task.destroy();
    return out.join("\n");
  }

  function loadScript(src) {
    return new Promise((ok, fail) => {
      if (document.querySelector(`script[src="${src}"]`)) return ok();
      const s = Object.assign(document.createElement("script"), { src, onload: ok, onerror: () => fail(new Error("load " + src)) });
      document.head.appendChild(s);
    });
  }

  async function readDocx(buf) {
    await loadScript("vendor/mammoth.browser.min.js");
    const ignoreImages = window.mammoth.images.imgElement(() => ({ src: "" }));
    const { value: html } = await window.mammoth.convertToHtml({ arrayBuffer: buf }, { convertImage: ignoreImages });
    const doc = new DOMParser().parseFromString(html, "text/html"); // inert document
    const lines = [];
    const walk = (el) => {
      for (const n of el.children) {
        const tag = n.tagName.toLowerCase();
        if (/^h[1-6]$/.test(tag)) lines.push("", "#".repeat(+tag[1]) + " " + n.textContent.trim());
        else if (tag === "li") lines.push("- " + n.textContent.trim());
        else if (tag === "ul" || tag === "ol") walk(n);
        else if (tag === "table") n.querySelectorAll("tr").forEach((tr) => lines.push([...tr.cells].map((c) => c.textContent.trim()).filter(Boolean).join(" | ")));
        else if (tag === "p") { const t = n.textContent.trim(); if (t) lines.push(t); }
        else walk(n);
      }
    };
    walk(doc.body);
    return lines.join("\n");
  }

  async function readImage(file, onProgress) {
    await loadScript("vendor/tesseract/tesseract.min.js");
    const worker = await window.Tesseract.createWorker(["eng", "spa", "por"], 1, {
      workerPath: new URL("vendor/tesseract/worker.min.js", location.href).href,
      corePath: new URL("vendor/tesseract/core/", location.href).href,
      langPath: new URL("vendor/tesseract/lang/", location.href).href,
      workerBlobURL: false,
      logger: (m) => m.status === "recognizing text" && onProgress && onProgress(Math.round(m.progress * 100)),
    });
    try {
      const { data } = await worker.recognize(file);
      return data.text;
    } finally {
      await worker.terminate();
    }
  }

  // "• Did X" / "● Did X" / "◦ Did X" -> "- Did X" so the tailoring can reorder bullets.
  function tidy(text) {
    return text
      .replace(/\r\n?/g, "\n")
      .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, "")
      .split("\n")
      .map((l) => l.replace(/\s+$/, "").replace(/^\s*[•●◦▪■►–·*]\s*/, "- "))
      .join("\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim()
      .slice(0, MAX_CHARS);
  }

  async function read(file, onProgress) {
    if (!file) throw new Error("no-file");
    if (file.size > MAX_BYTES) throw new Error("too-big");
    const buf = await file.arrayBuffer();
    const kind = sniff(new Uint8Array(buf.slice(0, 8192)), file.name);
    let text;
    if (kind === "pdf") text = await readPdf(buf);
    else if (kind === "docx") text = await readDocx(buf);
    else if (kind === "image") text = await readImage(file, onProgress);
    else if (kind === "text") text = new TextDecoder("utf-8", { fatal: false }).decode(buf);
    else throw new Error(kind === "doc" ? "old-doc" : "unsupported");
    text = tidy(text);
    if (!text) throw new Error(kind === "pdf" ? "pdf-empty" : "empty");
    return { text, kind };
  }

  return { read, sniff, tidy, MAX_BYTES };
})();
