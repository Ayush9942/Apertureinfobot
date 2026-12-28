# Apertureinfobot

A simple, dependency-free **Python** Telegram helper bot for [Aperture](https://github.com/Clash-Projects/aperture), built for **Cloudflare Python Workers** with **automatic webhook setup**.

## Files

- `worker.py` — **The entire Python bot.**
- `wrangler.toml` — Cloudflare Python Worker config.

## Bot Commands

| Command | What it does |
| --- | --- |
| `/start` | Menu |
| `/help` | Help submenu (addon setup, best addons, tutorials, with optional Telegram videos) |
| `/guide` | How to use Aperture (categories, playback, downloads, backups/addons) |
| `/sync` | Google Sign-In, MDBList, SIMKL & Trakt.tv (Beta) sync |
| `/faq` | FAQ, performance (Liquid Glass → Matte/Classic), 18+ filter & logs |
| `/bug <details>` | Sends a bug report straight to `ADMIN_CHAT_ID` |
| `/links` | Download APK, Updates channel, contact & GitHub links |
| `/id` | Shows the sender's Telegram chat ID |
| `/reply <user_id> <msg>` | Owner-only reply to a bug reporter |

## Adding Help Topics & Telegram Videos (Zero Cost)

Edit `HELP_ITEMS` near the top of `worker.py` — buttons are generated automatically.

- **By `file_id`:** Send or forward any video to your bot (from your `ADMIN_CHAT_ID` account). The bot replies with its `file_id` — paste it into `"video": "<file_id>"`.
- **From a channel:** Set `"from_chat_id": "@YourChannel"` and `"message_id": 42` (the bot must be in the channel).

Telegram serves the video directly from its own servers, so your Cloudflare Worker uses zero video bandwidth.

## Deploy to Cloudflare Workers

1. **Create a bot:** Message `@BotFather` on Telegram, run `/newbot`, and copy your bot token.
2. **Deploy:**
   ```bash
   npx wrangler login
   npx wrangler deploy
   ```
3. **Add your token in Cloudflare env** (or Dashboard → Workers → Settings → Variables and Secrets):
   ```bash
   npx wrangler secret put TELEGRAM_BOT_TOKEN
   ```
4. **Open your Worker URL once** (e.g. `https://apertureinfobot.<your-subdomain>.workers.dev`).
   That **automatically sets the Telegram webhook and slash command menu** for you — no `curl` command needed! (You can also visit `/setup` anytime to force a webhook refresh.)
5. **Enable bug reports:** Send `/id` to your bot on Telegram, copy the number, and add it as `ADMIN_CHAT_ID`:
   ```bash
   npx wrangler secret put ADMIN_CHAT_ID
   ```
6. **Enable 10-minute auto-delete for addon/provider messages (optional):** Create a free KV namespace, paste its ID into `wrangler.toml` under `CLEANUP_KV` (uncomment those 3 lines), and redeploy:
   ```bash
   npx wrangler kv namespace create CLEANUP_KV
   npx wrangler deploy
   ```

*(Optional: set `TELEGRAM_WEBHOOK_SECRET` for a custom secret, otherwise one is automatically derived from your bot token using HMAC-SHA256. Set `WORKER_URL` if you want to pin a specific custom domain for the webhook.)*