"""
Apertureinfobot — Minimal Telegram Helper Bot (Python for Cloudflare Workers)
Source: https://github.com/Clash-Projects/aperture

Required env variable in Cloudflare Workers:
  TELEGRAM_BOT_TOKEN       - From @BotFather (webhook sets itself automatically)

Optional env variables:
  ADMIN_CHAT_ID            - Your Telegram chat ID (send /id to the bot to get it)
  TELEGRAM_WEBHOOK_SECRET  - Custom secret (auto-derived from token if omitted)
  WORKER_URL               - Custom domain override (e.g. https://bot.example.com)
"""

import hashlib
import hmac
import html
import json
from urllib.parse import urlparse

try:
    from workers import Response, WorkerEntrypoint, fetch as cf_fetch
except ImportError:
    Response = None
    WorkerEntrypoint = object
    cf_fetch = None

REPO_URL = "https://github.com/Clash-Projects/aperture"
RELEASES_URL = "https://github.com/Clash-Projects/aperture/releases/latest"
ISSUES_URL = "https://github.com/Clash-Projects/aperture/issues"
UPDATES_URL = "https://t.me/Ayuuu_Release"
CONTACT_URL = "https://t.me/ayush9942"
BETA_APK = "https://github.com/clash-projects/aperture/releases"

BUG_PROMPT_MARKER = "🐞 Report a Bug"
MAX_BUG_LENGTH = 2000
MAX_REPLY_LENGTH = 2000

_registered_webhook_url = None

MAIN_MENU = {
    "inline_keyboard": [
        [
            {"text": "📘 Guide", "callback_data": "guide"},
            {"text": "🔄 Sync", "callback_data": "sync"},
        ],
        [
            {"text": "❓ FAQ", "callback_data": "faq"},
            {"text": "🐞 Bug Report", "callback_data": "bug"},
        ],
        [{"text": "🔗 Links", "callback_data": "links"}],
    ]
}

BOT_COMMANDS = [
    {"command": "start", "description": "Menu"},
    {"command": "guide", "description": "How to use Aperture"},
    {"command": "sync", "description": "Accounts & tracker sync"},
    {"command": "faq", "description": "FAQ & performance tips"},
    {"command": "bug", "description": "Report a bug"},
    {"command": "links", "description": "Download & official links"},
    {"command": "id", "description": "Your Telegram chat ID"},
    {"command": "help", "description": "Command list"},
]

HELP_TEXT = (
    "<b>Commands</b>\n"
    "/guide — How to use Aperture\n"
    "/sync — Google, MDBList, SIMKL &amp; Trakt sync\n"
    "/faq — FAQ, privacy &amp; performance tips\n"
    "/bug &lt;details&gt; — Send a bug report\n"
    "/links — Download APK &amp; official links\n"
    "/id — Show your Telegram chat ID"
)

GUIDE_TEXT = (
    "<b>📘 Aperture Guide</b>\n\n"
    "Open-source media hub for <b>Android 8.0+ phones, tablets &amp; Android TV</b>.\n"
    "• <b>Categories:</b> Movies &amp; TV, Anime, Manga, Novels &amp; Live Sports\n"
    "• <b>Playback:</b> HLS, ClearKey DASH, MP4, MKV, RTSP, audio/subtitle pickers, intro/outro skips, sleep timer, PiP &amp; external player handoff\n"
    "• <b>Downloads:</b> Saved offline in <code>Downloads/Aperture/&lt;Title&gt;/</code>\n"
    "• <b>Backups &amp; addons:</b> One-file JSON backup/restore and addon imports via Storage Access Framework\n"
    "• <b>Profiles:</b> Up to 6 watch profiles (including Kids Profile)\n\n"
    f'Latest APK: <a href="{RELEASES_URL}">GitHub Releases</a>\n'
    "<i>Aperture does not host any copyrighted media.</i>"
)

SYNC_TEXT = (
    "<b>🔄 Accounts &amp; Sync</b>\n"
    "Open <b>Settings → Accounts &amp; sync</b>:\n\n"
    "• <b>Google Sign-In (optional):</b> Multi-device sync &amp; up to 6 profiles\n"
    "• <b>MDBList:</b> PKCE, TV Code, or API Key\n"
    "• <b>SIMKL:</b> PKCE (mobile) &amp; TV PIN Code\n"
    "• <b>Trakt.tv (Beta):</b> OAuth 2.0 PKCE\n\n"
    "Use <b>Sync everything to all apps</b> to transfer your full merged on-device library across every connected service."
)

FAQ_TEXT = (
    "<b>❓ FAQ</b>\n\n"
    "<b>• Do I need an account?</b>\n"
    "No. Home, Search, Library, Downloads, Readers &amp; Playback work locally without signing in. No ads or trackers.\n\n"
    "<b>• Slow on older phones or TV boxes?</b>\n"
    "Switch from <b>Liquid Glass</b> to <b>Matte / Classic</b> to turn off live blur shaders.\n\n"
    "<b>• 18+ filter?</b>\n"
    "Built-in 18+ content filter is included (and safe-only APK builds exist).\n\n"
    "<b>• Where are bug logs?</b>\n"
    "<b>Settings → Diagnostics</b> has rotating diagnostic logs you can include with /bug."
)

BUG_PROMPT_TEXT = (
    f"<b>{BUG_PROMPT_MARKER}</b>\n\n"
    "Reply with (or send <code>/bug your details</code>):\n"
    "• What went wrong &amp; steps to reproduce\n"
    "• Device (Phone / Tablet / Android TV) &amp; Aperture version\n"
    "• Logs from <b>Settings → Diagnostics</b> if helpful\n\n"
    f'Public tracker: <a href="{ISSUES_URL}">GitHub Issues</a>'
)

LINKS_TEXT = (
    "<b>🔗 Aperture Links</b>\n\n"
    f'• <a href="{RELEASES_URL}">Download Latest APK</a>\n'
    f'• <a href="{UPDATES_URL}">Telegram Updates Channel</a>\n'
    f'• <a href="{CONTACT_URL}">Developer Contact (Ayush)</a>\n'
    f'• <a href="{ISSUES_URL}">GitHub Issues</a>\n'
    f'• <a href="{REPO_URL}">GitHub Repository</a>\n'
    f'• <a href="{BETA_APK}">Beta apk </a>'
)


def get_env(env, name, default=""):
    if isinstance(env, dict):
        value = env.get(name, default)
    else:
        value = getattr(env, name, default)
    return str(value) if value is not None else default


def get_webhook_secret(env):
    custom = get_env(env, "TELEGRAM_WEBHOOK_SECRET").strip()
    if custom:
        return custom
    token = get_env(env, "TELEGRAM_BOT_TOKEN").strip()
    if not token:
        return ""
    return hmac.new(token.encode("utf-8"), b"apertureinfobot-webhook", hashlib.sha256).hexdigest()


def escape(text):
    return html.escape(str(text), quote=False)


async def call_telegram(env, method, payload, fetch_fn=None):
    token = get_env(env, "TELEGRAM_BOT_TOKEN").strip()
    url = f"https://api.telegram.org/bot{token}/{method}"

    if fetch_fn is not None:
        return await fetch_fn(url, payload)

    response = await cf_fetch(
        url,
        method="POST",
        headers={"content-type": "application/json"},
        body=json.dumps(payload),
    )
    try:
        return json.loads(await response.text())
    except Exception:
        return {"ok": False}


async def reply(env, chat_id, text, reply_markup=None, fetch_fn=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return await call_telegram(env, "sendMessage", payload, fetch_fn=fetch_fn)


async def ensure_webhook(env, request_url, force=False, fetch_fn=None):
    """Auto-register webhook + command menu once TELEGRAM_BOT_TOKEN is set."""
    global _registered_webhook_url

    token = get_env(env, "TELEGRAM_BOT_TOKEN").strip()
    if not token:
        return {"status": "missing_token"}

    override = get_env(env, "WORKER_URL").strip().rstrip("/")
    if override:
        base_url = override
    else:
        parsed = urlparse(request_url)
        if parsed.scheme != "https" or not parsed.hostname:
            return {"status": "skipped_non_https"}
        if parsed.hostname in ("localhost", "127.0.0.1"):
            return {"status": "skipped_local"}
        base_url = f"{parsed.scheme}://{parsed.netloc}"

    webhook_url = f"{base_url}/webhook"
    secret = get_webhook_secret(env)

    if not force and _registered_webhook_url == webhook_url:
        return {"status": "ok", "webhook_url": webhook_url, "auto_registered": False}

    if not force:
        info = await call_telegram(env, "getWebhookInfo", {}, fetch_fn=fetch_fn)
        current_url = (info.get("result") or {}).get("url", "") if info.get("ok") else ""
        if current_url == webhook_url:
            _registered_webhook_url = webhook_url
            return {"status": "ok", "webhook_url": webhook_url, "auto_registered": False}

    result = await call_telegram(
        env,
        "setWebhook",
        {
            "url": webhook_url,
            "secret_token": secret,
            "allowed_updates": ["message", "callback_query"],
        },
        fetch_fn=fetch_fn,
    )

    if result.get("ok"):
        _registered_webhook_url = webhook_url
        await call_telegram(env, "setMyCommands", {"commands": BOT_COMMANDS}, fetch_fn=fetch_fn)
        return {"status": "registered", "webhook_url": webhook_url, "auto_registered": True}

    return {"status": "error", "error": result.get("description", "Failed to set webhook")}


async def send_bug_prompt(env, chat_id, fetch_fn=None):
    await reply(
        env,
        chat_id,
        BUG_PROMPT_TEXT,
        reply_markup={
            "force_reply": True,
            "input_field_placeholder": "Describe the bug here...",
        },
        fetch_fn=fetch_fn,
    )


async def forward_bug_report(env, sender_chat_id, user, raw_details, fetch_fn=None):
    details = raw_details.strip()[:MAX_BUG_LENGTH]
    if not details:
        await send_bug_prompt(env, sender_chat_id, fetch_fn=fetch_fn)
        return

    admin_id = get_env(env, "ADMIN_CHAT_ID").strip()
    if not admin_id:
        await reply(
            env,
            sender_chat_id,
            f'Bug forwarding is not set up yet. Please report it on <a href="{ISSUES_URL}">GitHub Issues</a>.',
            fetch_fn=fetch_fn,
        )
        return

    name_parts = [user.get("first_name"), user.get("last_name")]
    full_name = " ".join(p for p in name_parts if p) or "Unknown"
    username = f' (@{escape(user["username"])})' if user.get("username") else ""
    user_id = str(user.get("id") or sender_chat_id)

    admin_msg = (
        "<b>🐞 New Bug Report — Aperture</b>\n\n"
        f"<b>From:</b> {escape(full_name)}{username}\n"
        f"<b>User ID:</b> <code>{escape(user_id)}</code>\n\n"
        f"{escape(details)}\n\n"
        f"<i>Reply:</i> <code>/reply {escape(user_id)} message</code>"
    )

    result = await call_telegram(
        env,
        "sendMessage",
        {
            "chat_id": admin_id,
            "text": admin_msg,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
        fetch_fn=fetch_fn,
    )

    if result.get("ok"):
        await reply(
            env,
            sender_chat_id,
            f'✅ Bug report sent. You can also track it on <a href="{ISSUES_URL}">GitHub Issues</a>.',
            reply_markup=MAIN_MENU,
            fetch_fn=fetch_fn,
        )
    else:
        await reply(
            env,
            sender_chat_id,
            f'⚠️ Could not send report right now. Please try <a href="{ISSUES_URL}">GitHub Issues</a>.',
            fetch_fn=fetch_fn,
        )


async def handle_admin_reply(env, chat_id, user, args, fetch_fn=None):
    admin_id = get_env(env, "ADMIN_CHAT_ID").strip()
    is_admin = bool(admin_id) and str(chat_id) == admin_id and str(user.get("id", "")) == admin_id

    if not is_admin:
        await reply(env, chat_id, "Owner only.", fetch_fn=fetch_fn)
        return

    target_id = args[0] if args else ""
    reply_text = " ".join(args[1:]).strip()[:MAX_REPLY_LENGTH]

    if not target_id.isdigit() or not reply_text:
        await reply(env, chat_id, "Usage: <code>/reply &lt;user_id&gt; &lt;message&gt;</code>", fetch_fn=fetch_fn)
        return

    result = await call_telegram(
        env,
        "sendMessage",
        {
            "chat_id": target_id,
            "text": f"<b>💬 Developer Reply:</b>\n\n{escape(reply_text)}",
            "parse_mode": "HTML",
        },
        fetch_fn=fetch_fn,
    )

    if result.get("ok"):
        await reply(env, chat_id, f"✅ Sent to <code>{escape(target_id)}</code>.", fetch_fn=fetch_fn)
    else:
        await reply(env, chat_id, f"⚠️ Failed to send to <code>{escape(target_id)}</code>.", fetch_fn=fetch_fn)


async def handle_button_click(query, env, fetch_fn=None):
    chat_id = ((query.get("message") or {}).get("chat") or {}).get("id")
    if not chat_id:
        return

    await call_telegram(
        env,
        "answerCallbackQuery",
        {"callback_query_id": query.get("id", "")},
        fetch_fn=fetch_fn,
    )

    pages = {
        "guide": GUIDE_TEXT,
        "sync": SYNC_TEXT,
        "faq": FAQ_TEXT,
        "links": LINKS_TEXT,
    }
    data = query.get("data", "")
    if data == "bug":
        await send_bug_prompt(env, chat_id, fetch_fn=fetch_fn)
    else:
        await reply(env, chat_id, pages.get(data, HELP_TEXT), MAIN_MENU, fetch_fn=fetch_fn)


async def handle_message(message, env, fetch_fn=None):
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    user = message.get("from") or {}
    text = (message.get("text") or "").strip()
    if not chat_id or not text:
        return

    # Stateless bug reply handling
    replied = message.get("reply_to_message") or {}
    replied_text = replied.get("text") or ""
    if (
        chat.get("type") == "private"
        and (replied.get("from") or {}).get("is_bot")
        and replied_text.startswith(BUG_PROMPT_MARKER)
        and not text.startswith("/")
    ):
        await forward_bug_report(env, chat_id, user, text, fetch_fn=fetch_fn)
        return

    parts = text.split()
    command = parts[0].lower().split("@")[0]
    args = parts[1:]
    args_text = text[len(parts[0]):].strip()

    if command == "/start":
        name = escape(user.get("first_name") or "there")
        welcome = f"<b>👋 Hi {name}!</b>\nAperture helper bot — pick a topic below or send /help."
        await reply(env, chat_id, welcome, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/help":
        await reply(env, chat_id, HELP_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/guide":
        await reply(env, chat_id, GUIDE_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/sync":
        await reply(env, chat_id, SYNC_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/faq":
        await reply(env, chat_id, FAQ_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/links":
        await reply(env, chat_id, LINKS_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/id":
        await reply(env, chat_id, f"Chat ID: <code>{escape(chat_id)}</code>", fetch_fn=fetch_fn)
    elif command == "/bug":
        if not args_text:
            await send_bug_prompt(env, chat_id, fetch_fn=fetch_fn)
        else:
            await forward_bug_report(env, chat_id, user, args_text, fetch_fn=fetch_fn)
    elif command == "/reply":
        await handle_admin_reply(env, chat_id, user, args, fetch_fn=fetch_fn)
    elif chat.get("type") == "private":
        await reply(env, chat_id, "Send /help or tap a button below.", MAIN_MENU, fetch_fn=fetch_fn)


async def handle_update(update, env, fetch_fn=None):
    if not isinstance(update, dict):
        return
    if "callback_query" in update and isinstance(update["callback_query"], dict):
        await handle_button_click(update["callback_query"], env, fetch_fn=fetch_fn)
    elif "message" in update and isinstance(update["message"], dict):
        await handle_message(update["message"], env, fetch_fn=fetch_fn)


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        path = urlparse(request.url).path

        if request.method == "GET" and path in ("/", "/api/health", "/setup"):
            webhook_status = await ensure_webhook(
                self.env,
                request.url,
                force=(path == "/setup"),
            )
            return Response.json(
                {
                    "ok": True,
                    "name": "Apertureinfobot",
                    "webhook": webhook_status.get("status"),
                }
            )

        if request.method == "POST" and path == "/webhook":
            if not get_env(self.env, "TELEGRAM_BOT_TOKEN").strip():
                return Response.json({"error": "TELEGRAM_BOT_TOKEN is not set"}, status=500)

            expected_secret = get_webhook_secret(self.env)
            received_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token") or ""
            if not hmac.compare_digest(received_secret, expected_secret):
                return Response("Unauthorized", status=401)

            try:
                update = json.loads(await request.text())
            except Exception:
                return Response("Invalid JSON", status=400)

            try:
                await handle_update(update, self.env)
            except Exception as err:
                print(f"Error handling update: {err}")

            return Response("OK", status=200)

        return Response("Not Found", status=404)
