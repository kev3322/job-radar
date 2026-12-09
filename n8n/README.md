# job-radar with n8n

Two ways to use [n8n](https://n8n.io) (free when self-hosted: `docker run -it --rm -p 5678:5678 n8nio/n8n`):

| File | Use it for |
|---|---|
| `job-radar-webhook-receiver.json` | **Recommended.** The Python bot does the search and scoring (every source, filter and language) and posts the result to n8n through a webhook. n8n forwards it to Telegram, Gmail, Google Sheets, WhatsApp, Notion… with its own nodes, no code. |
| `job-radar-standalone.json` | Everything inside n8n, no Python: every 6 hours it searches freehire.me, scores with a Code node and sends to Telegram. Simpler, less complete. |

n8n does not need Vercel: the dashboard (`web/`) and n8n are independent. Use the dashboard to track
applications and n8n to route notifications wherever you want.

## Steps (receiver)

1. In n8n: **Workflows → Import from File** → `job-radar-webhook-receiver.json`.
2. Set up the Telegram and Gmail credentials in their nodes (or delete those nodes).
3. Activate the workflow and copy the **Production URL** of the Webhook node.
4. In GitHub (Settings → Secrets → Actions) create `WEBHOOK_URL` with that URL and set `channels: [webhook]` in `config.yaml`.
   If n8n runs on your own computer it must be reachable from the internet (n8n Cloud, a VPS, or a tunnel such as Cloudflare Tunnel).

> `$env.TELEGRAM_CHAT_ID` and `$env.EMAIL_TO` are read from n8n environment variables; you can also type the values into the nodes.
