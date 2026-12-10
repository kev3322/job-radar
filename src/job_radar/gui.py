"""The setup window (tkinter, included with Python): a few pages with buttons, no commands to type.

Started by `job-radar setup` when the computer has a screen; `job-radar setup --terminal` asks the same
questions in the terminal. The logic lives in wizard.py, this file only draws it.
"""

from __future__ import annotations

import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import careerops, local, wizard
from .fields import FIELDS
from .wizard import COUNTRY_CHOICES, LANGS, MODES, T

PAD = {"padx": 10, "pady": 4}


class Ordered(ttk.Frame):
    """A list you can add to and reorder: first item = most wanted."""

    def __init__(self, master, t: dict, values: list[str], choices: list[str], label=lambda v: v, free=True, height=5):
        super().__init__(master)
        self.label, self.choices = label, choices
        self.values = list(values)
        self.box = tk.Listbox(self, height=height, activestyle="none", exportselection=False)
        self.box.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.pick = ttk.Combobox(self, values=[label(c) for c in choices], state="normal" if free else "readonly", width=22)
        self.pick.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        ttk.Button(self, text=t["add"], command=self.add).grid(row=1, column=1, sticky="ew", padx=(8, 0))
        row = ttk.Frame(self)
        row.grid(row=2, column=1, sticky="ew", padx=(8, 0))
        ttk.Button(row, text="▲ " + t["up"], command=lambda: self.move(-1)).pack(side="left", expand=True, fill="x")
        ttk.Button(row, text="▼ " + t["down"], command=lambda: self.move(1)).pack(side="left", expand=True, fill="x")
        ttk.Button(self, text=t["remove"], command=self.remove).grid(row=3, column=1, sticky="ew", padx=(8, 0))
        self.columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self, select: int | None = None) -> None:
        self.box.delete(0, "end")
        for i, v in enumerate(self.values, 1):
            self.box.insert("end", f"{i}. {self.label(v)}")
        if select is not None and self.values:
            self.box.selection_set(select)

    def add(self) -> None:
        shown = self.pick.get().strip()
        if not shown:
            return
        by_label = {self.label(c): c for c in self.choices}
        value = by_label.get(shown, shown)
        if value not in self.values:
            self.values.append(value)
        self.pick.set("")
        self.refresh(len(self.values) - 1)

    def selected(self) -> int | None:
        sel = self.box.curselection()
        return sel[0] if sel else None

    def move(self, step: int) -> None:
        i = self.selected()
        if i is None or not 0 <= i + step < len(self.values):
            return
        self.values[i], self.values[i + step] = self.values[i + step], self.values[i]
        self.refresh(i + step)

    def remove(self) -> None:
        i = self.selected()
        if i is not None:
            del self.values[i]
            self.refresh(min(i, len(self.values) - 1) if self.values else None)


class App:
    def __init__(self, root: tk.Tk, home: Path, lang: str, schedule: bool):
        self.root, self.home, self.lang, self.schedule = root, home, lang, schedule
        self.t = t = T[lang]
        self.a = wizard.defaults(lang)
        root.title(t["title"])
        root.geometry("760x620")
        root.minsize(680, 560)
        self.body = ttk.Frame(root)
        self.body.pack(fill="both", expand=True, padx=14, pady=10)
        nav = ttk.Frame(root)
        nav.pack(fill="x", padx=14, pady=(0, 12))
        self.back = ttk.Button(nav, text="◀ " + t["back"], command=lambda: self.go(-1))
        self.back.pack(side="left")
        self.next = ttk.Button(nav, text=t["next"] + " ▶", command=lambda: self.go(1))
        self.next.pack(side="right")
        self.step = ttk.Label(nav)
        self.step.pack(side="right", padx=12)
        self.pages = [self.page_cv, self.page_job, self.page_where, self.page_prio, self.page_delivery]
        self.i = 0
        self.show()

    # ---------------------------------------------------------------- helpers
    def clear(self) -> ttk.Frame:
        for w in self.body.winfo_children():
            w.destroy()
        return self.body

    def title(self, f, text: str) -> None:
        ttk.Label(f, text=text, font=("TkDefaultFont", 14, "bold"), wraplength=700, justify="left").pack(anchor="w", pady=(0, 8))

    def label(self, f, text: str) -> None:
        ttk.Label(f, text=text, wraplength=700, justify="left").pack(anchor="w", pady=(10, 2))

    def entry(self, f, value: str) -> tk.StringVar:
        var = tk.StringVar(value=value)
        ttk.Entry(f, textvariable=var).pack(fill="x")
        return var

    def show(self) -> None:
        self.save = lambda: True
        self.pages[self.i]()
        self.back.configure(state="normal" if self.i else "disabled")
        last = self.i == len(self.pages) - 1
        self.next.configure(text=self.t["finish"] if last else self.t["next"] + " ▶")
        self.step.configure(text=f"{self.i + 1} / {len(self.pages)}")

    def go(self, step: int) -> None:
        if step > 0 and not self.save():
            return
        if step > 0 and self.i == len(self.pages) - 1:
            return self.finish()
        self.i = max(0, min(len(self.pages) - 1, self.i + step))
        self.show()

    # ------------------------------------------------------------------ pages
    def page_cv(self) -> None:
        t, f = self.t, self.clear()
        self.title(f, t["title"])
        ttk.Label(f, text=t["hello"], wraplength=700, justify="left").pack(anchor="w")
        self.label(f, t["cv"])
        row = ttk.Frame(f)
        row.pack(fill="x")
        status = ttk.Label(f, wraplength=700, justify="left", foreground="#1d4ed8")
        status.pack(anchor="w", pady=6)

        def show_cv():
            if self.a.get("cv_file"):
                status.configure(text=Path(self.a["cv_file"]).name + "\n" + t["cv_ok"].format(
                    f=", ".join(FIELDS[x]["label"][self.lang] for x in self.a["fields"]), s=", ".join(self.a["skills"]) or "-"))
            else:
                status.configure(text=t["cv_none"])

        def pick():
            path = filedialog.askopenfilename(parent=self.root, title=t["cv"], filetypes=[
                ("CV", "*.pdf *.docx *.txt *.md *.png *.jpg *.jpeg"), ("*", "*.*")])
            if not path:
                return
            try:
                fields, skills = wizard.read_cv(path)
            except Exception as e:
                messagebox.showerror(t["title"], t["cv_bad"].format(e=e), parent=self.root)
                return
            self.a.update(cv_file=path, fields=fields or self.a["fields"], skills=skills)
            show_cv()
        ttk.Button(row, text=t["cv_pick"], command=pick).pack(side="left")
        show_cv()

        co = ttk.Frame(f)
        co.pack(fill="x", pady=(24, 0))
        ttk.Label(co, text=t["careerops"], wraplength=520, justify="left").pack(side="left")
        ttk.Button(co, text="career-ops", command=self.careerops_window).pack(side="right")

    def page_job(self) -> None:
        t, f = self.t, self.clear()
        self.title(f, t["fields"])
        grid = ttk.Frame(f)
        grid.pack(fill="x")
        checks = {}
        for n, key in enumerate(FIELDS):
            var = tk.BooleanVar(value=key in self.a["fields"])
            ttk.Checkbutton(grid, text=FIELDS[key]["label"][self.lang], variable=var).grid(
                row=n // 2, column=n % 2, sticky="w", padx=4, pady=1)
            checks[key] = var
        chosen = [k for k, v in checks.items() if v.get()] or ["tech"]
        self.label(f, t["roles"].format(ex=wizard.example_roles(chosen, self.lang)))
        roles = self.entry(f, ", ".join(self.a["roles"]))
        self.label(f, t["skills"])
        skills = self.entry(f, ", ".join(self.a["skills"]))
        self.label(f, t["level"])
        level = ttk.Combobox(f, state="readonly", values=list(t["levels"].values()))
        level.current(int(self.a["level"]) - 1)
        level.pack(anchor="w")
        self.label(f, t["langs"])
        langs = self.entry(f, wizard.languages_text(self.a["languages"], self.lang))

        def save():
            rs = [x.strip() for x in roles.get().split(",") if x.strip()]
            if not rs:
                messagebox.showwarning(t["title"], t["need_roles"], parent=self.root)
                return False
            self.a.update(fields=[k for k, v in checks.items() if v.get()] or ["tech"], roles=rs,
                          skills=[x.strip() for x in skills.get().split(",") if x.strip()],
                          level=str(level.current() + 1), languages=wizard.parse_languages(langs.get()) or self.a["languages"])
            return True
        self.save = save

    def page_where(self) -> None:
        t, f = self.t, self.clear()
        self.title(f, t["modes"])
        modes = Ordered(f, t, self.a["modes"], MODES, label=lambda m: t.get(m, m), free=False, height=3)
        modes.pack(fill="x")
        self.label(f, t["country"])
        country = self.entry(f, self.a["country"])
        self.label(f, t["city"])
        city = self.entry(f, self.a["city"])
        self.label(f, t["salary"])
        salary = tk.StringVar(value=str(self.a["min_salary"]))
        ttk.Spinbox(f, from_=0, to=50000, increment=100, textvariable=salary, width=10).pack(anchor="w")
        nosal = tk.BooleanVar(value=self.a["include_without_salary"])
        ttk.Checkbutton(f, text=t["nosal"], variable=nosal).pack(anchor="w", pady=6)

        def save():
            self.a.update(modes=modes.values or ["remote"], country=country.get().strip(), city=city.get().strip(),
                          min_salary=int("".join(c for c in salary.get() if c.isdigit()) or 0),
                          include_without_salary=nosal.get())
            return True
        self.save = save

    def page_prio(self) -> None:
        t, f = self.t, self.clear()
        self.title(f, t["p_countries"])
        choices = COUNTRY_CHOICES[self.lang] + ([self.a["country"]] if self.a["country"] else [])
        countries = Ordered(f, t, self.a["prio_countries"], choices, free=True, height=6)
        countries.pack(fill="x")
        self.label(f, t["p_langs"])
        all_langs = list(dict.fromkeys(list(self.a["languages"]) + LANGS))
        langs = Ordered(f, t, self.a["prio_languages"], all_langs, label=str.upper, free=False, height=3)
        langs.pack(fill="x")
        usd = tk.BooleanVar(value=self.a["usd"])
        ttk.Checkbutton(f, text=t["p_usd"], variable=usd).pack(anchor="w", pady=10)

        def save():
            self.a.update(prio_countries=countries.values, prio_languages=langs.values, usd=usd.get())
            return True
        self.save = save

    def page_delivery(self) -> None:
        t, f = self.t, self.clear()
        self.title(f, t["folder"])
        row = ttk.Frame(f)
        row.pack(fill="x")
        folder = tk.StringVar(value=self.a["pdf_folder"])
        ttk.Entry(row, textvariable=folder).pack(side="left", fill="x", expand=True)

        def pick():
            d = filedialog.askdirectory(parent=self.root, initialdir=str(Path(folder.get()).parent), mustexist=False)
            if d:
                folder.set(d)
        ttk.Button(row, text=t["folder_pick"], command=pick).pack(side="left", padx=(8, 0))

        self.label(f, t["when"])
        mode = tk.StringVar(value="at" if self.a.get("at") else "every")
        r1 = ttk.Frame(f)
        r1.pack(fill="x", pady=2)
        ttk.Radiobutton(r1, text=t["every"], value="every", variable=mode).pack(side="left")
        every = tk.StringVar(value=f"{self.a.get('every') or 10:g}")
        ttk.Spinbox(r1, from_=1, to=72, textvariable=every, width=5).pack(side="left", padx=8)
        r2 = ttk.Frame(f)
        r2.pack(fill="x", pady=2)
        ttk.Radiobutton(r2, text=t["at"], value="at", variable=mode).pack(side="left")
        at = tk.StringVar(value=", ".join(self.a.get("at") or ["08:00", "18:00"]))
        ttk.Entry(r2, textvariable=at, width=20).pack(side="left", padx=8)
        notify = tk.BooleanVar(value=self.a["notify"])
        ttk.Checkbutton(f, text=t["notify"], variable=notify).pack(anchor="w", pady=(14, 0))

        def save():
            try:
                if mode.get() == "at":
                    self.a.update(at=local.parse_times(at.get()), every=None)
                else:
                    self.a.update(every=float(every.get().replace(",", ".")), at=None)
            except ValueError as e:
                messagebox.showwarning(t["title"], t["bad_times"].format(e=e), parent=self.root)
                return False
            self.a.update(pdf_folder=folder.get().strip() or wizard.default_folder(self.lang), notify=notify.get())
            return True
        self.save = save

    # ------------------------------------------------------------------ end
    def finish(self) -> None:
        t = self.t
        out = wizard.finish(self.a, self.home, self.schedule)
        f = self.clear()
        self.back.pack_forget()
        self.next.pack_forget()
        self.step.pack_forget()
        self.title(f, "✓")
        msg = t["saved"].format(p=out["profile"], c=out["config"])
        if out.get("schedule"):
            msg += "\n\n" + t["sched"].format(w=out["schedule"])
        if out.get("schedule_error"):
            msg += "\n\n" + t["sched_fail"].format(e=out["schedule_error"])
        ttk.Label(f, text=msg, wraplength=700, justify="left").pack(anchor="w")
        status = ttk.Label(f, wraplength=700, justify="left", foreground="#1d4ed8")
        status.pack(anchor="w", pady=12)
        progress = ttk.Progressbar(f, mode="indeterminate")
        buttons = ttk.Frame(f)
        buttons.pack(fill="x", pady=8)

        def run():
            run_btn.configure(state="disabled")
            status.configure(text=t["running"])
            progress.pack(fill="x")
            progress.start(12)
            result = {}
            threading.Thread(target=lambda: result.update(r=wizard.run_now(self.home)), daemon=True).start()

            def poll():
                if "r" not in result:
                    return self.root.after(500, poll)
                progress.stop()
                progress.pack_forget()
                run_btn.configure(state="normal")
                code, pdf = result["r"]
                if pdf:
                    status.configure(text=t["done"].format(n=pdf))
                    wizard.open_path(pdf)
                else:
                    status.configure(text=t["no_new"])
            poll()
        run_btn = ttk.Button(buttons, text=t["run_now"], command=run)
        run_btn.pack(side="left")

        def open_folder():
            p = Path(self.a["pdf_folder"]).expanduser()
            p.mkdir(parents=True, exist_ok=True)
            wizard.open_path(p)
        ttk.Button(buttons, text=t["open_folder"], command=open_folder).pack(side="left", padx=8)
        ttk.Button(buttons, text=t["close"], command=self.root.destroy).pack(side="right")

    def careerops_window(self) -> None:
        p = careerops.parts(self.lang, None)
        win = tk.Toplevel(self.root)
        win.title(p["title"])
        win.geometry("640x520")
        box = ttk.Frame(win)
        box.pack(fill="both", expand=True, padx=14, pady=12)
        ttk.Label(box, text=p["title"], font=("TkDefaultFont", 14, "bold")).pack(anchor="w")
        ttk.Label(box, text=p["what"], wraplength=600, justify="left").pack(anchor="w", pady=6)
        stars = ttk.Label(box, text=p["stars"], font=("TkDefaultFont", 11, "bold"))
        stars.pack(anchor="w", pady=4)
        ttk.Label(box, text=p["needs"], wraplength=600, justify="left").pack(anchor="w", pady=4)
        ttk.Label(box, text=p["how"], wraplength=600, justify="left").pack(anchor="w", pady=(10, 2))
        cmds = "\n".join(p["commands"])
        text = tk.Text(box, height=len(p["commands"]) + 1, font=("TkFixedFont", 11))
        text.insert("1.0", cmds)
        text.configure(state="disabled")
        text.pack(fill="x")
        row = ttk.Frame(box)
        row.pack(fill="x", pady=8)

        def copy():
            win.clipboard_clear()
            win.clipboard_append(cmds)
        ttk.Button(row, text=p["copy"], command=copy).pack(side="left")
        ttk.Button(row, text="GitHub", command=lambda: webbrowser.open(p["url"])).pack(side="left", padx=8)
        ttk.Button(row, text="Node.js", command=lambda: webbrowser.open(careerops.NODE_URL)).pack(side="left")
        ttk.Label(box, text=p["after"], wraplength=600, justify="left").pack(anchor="w", pady=6)

        def load_stars():  # the GitHub call must not freeze the window
            n = careerops.stars()
            if n is not None:
                win.after(0, lambda: stars.configure(text=careerops.parts(self.lang, n)["stars"]))
        threading.Thread(target=load_stars, daemon=True).start()


def choose_language(root: tk.Tk) -> str | None:
    chosen = {}
    root.title("job-radar")
    root.geometry("420x220")
    f = ttk.Frame(root)
    f.pack(fill="both", expand=True, padx=20, pady=20)
    ttk.Label(f, text="Idioma / Language / Idioma", font=("TkDefaultFont", 13, "bold")).pack(pady=(0, 14))
    for code, name in (("es", "Español"), ("en", "English"), ("pt", "Português")):
        ttk.Button(f, text=name, command=lambda c=code: (chosen.update(lang=c), f.destroy(), root.quit())).pack(fill="x", pady=3)
    root.mainloop()
    return chosen.get("lang")


def run(home: Path, lang: str | None = None, schedule: bool = True) -> int:
    root = tk.Tk()
    try:
        ttk.Style(root).theme_use("vista" if "vista" in ttk.Style(root).theme_names() else "clam")
    except tk.TclError:
        pass
    lang = lang or choose_language(root)
    if not lang:
        return 1
    App(root, home, lang, schedule)
    root.mainloop()
    return 0
