# ==============================================================================
#  1. IMPORTS
# ==============================================================================
import hashlib
import hmac
import html
import json
import time
from urllib.parse import urlparse

try:
    from workers import Response, WorkerEntrypoint, fetch as cf_fetch
except ImportError:
    Response = None
    WorkerEntrypoint = object
    cf_fetch = None


# ==============================================================================
#  2. CONFIG & LINKS
# ==============================================================================
REPO_URL = "https://github.com/Clash-Projects/aperture"
RELEASES_URL = "https://github.com/Clash-Projects/aperture/releases/latest"
ISSUES_URL = "https://github.com/Clash-Projects/aperture/issues"
UPDATES_URL = "https://t.me/Ayuuu_Release"
CONTACT_URL = "https://t.me/ayush9942"
BETA_APK = "https://github.com/clash-projects/aperture/releases"
BEST_ADDONS_URL = "https://ayush9942.github.io/Aperture-addons-/#top"
ADDONS_SITE_URL = "https://ayush9942.github.io/Aperture-addons-/"
TUTORIAL_CHAT_ID = "-1005661232919"
APERTURE_TUTORIAL_MSG_ID = 54
CLOUDSTREAM_TUTORIAL_MSG_ID = 53

BUG_PROMPT_MARKER = "🐞 Report a Bug"
MAX_BUG_LENGTH = 2000
MAX_REPLY_LENGTH = 2000
AUTO_DELETE_SECONDS = 600
DELETE_QUEUE_KEY = "delete_queue"
MAX_DELETE_QUEUE = 500

_registered_webhook_url = None


# ==============================================================================
#  3. MENUS & HELP ITEMS
# ==============================================================================
MAIN_MENU = {
    "inline_keyboard": [
        [
            {"text": "🧩 Addons", "callback_data": "addons", "style": "primary"},
            {"text": "📚 Help", "callback_data": "help", "style": "success"},
        ],
        [
            {"text": "📘 Guide", "callback_data": "guide", "style": "primary"},
            {"text": "🔄 Sync", "callback_data": "sync", "style": "success"},
        ],
        [
            {"text": "❓ FAQ", "callback_data": "faq"},
            {"text": "🐞 Bug Report", "callback_data": "bug", "style": "danger"},
        ],
        [
            {"text": "🔗 Links", "callback_data": "links", "style": "primary"},
        ],
    ]
}

ADDONS_MENU = {
    "inline_keyboard": [
        [
            {"text": "🎬 Movies", "callback_data": "addons:movies", "style": "primary"},
            {"text": "🍥 Anime", "callback_data": "addons:anime", "style": "success"},
        ],
        [
            {"text": "📖 Manga", "callback_data": "addons:manga"},
            {"text": "📚 Novel", "callback_data": "addons:novel"},
        ],
        [
            {"text": "⚽ Sports", "callback_data": "addons:sports", "style": "success"},
            {"text": "📡 Live", "callback_data": "addons:live", "style": "danger"},
        ],
        [
            {"text": "⬅ Back to Menu", "callback_data": "menu"},
        ],
    ]
}

PROVIDER_MENU = {
    "inline_keyboard": [
        [
            {"text": "Aperture", "callback_data": "provider:aperture", "style": "primary"},
            {"text": "CloudStream", "callback_data": "provider:cloudstream", "style": "success"},
        ],
        [
            {"text": "⬅ Back to Addons", "callback_data": "addons"},
            {"text": "🏠 Menu", "callback_data": "menu"},
        ],
    ]
}

ADDONS_BACK_MENU = {
    "inline_keyboard": [
        [
            {"text": "⬅ Back to Addons", "callback_data": "addons", "style": "primary"},
            {"text": "🏠 Menu", "callback_data": "menu"},
        ]
    ]
}

HELP_BACK_MENU = {
    "inline_keyboard": [
        [
            {"text": "⬅ Back to Help", "callback_data": "help", "style": "primary"},
            {"text": "🏠 Menu", "callback_data": "menu"},
        ]
    ]
}

APERTURE_TUTORIAL_TEXT = (
    "<b>🎬 Addon Provider Tutorial</b>\n\n"
    "Watch this video to see how to add one of the Aperture addon providers.\n\n"
    "<b>Tip:</b> Sometimes an addon won't load a stream on the first try — tap it a few times and it will load normally.\n\n"
    f'Best addons: <a href="{BEST_ADDONS_URL}">Aperture Addons</a>'
)

ADDON_GUIDES = {
    "aperture": {
        "text": APERTURE_TUTORIAL_TEXT,
        "video": "",
        "from_chat_id": TUTORIAL_CHAT_ID,
        "message_id": APERTURE_TUTORIAL_MSG_ID,
        "auto_delete": True,
    },
    "cloudstream": {
        "text": (
            "<b>☁️ CloudStream Tutorial</b>\n\n"
            "Go in any browser and search as guided."
        ),
        "video": "",
        "from_chat_id": TUTORIAL_CHAT_ID,
        "message_id": CLOUDSTREAM_TUTORIAL_MSG_ID,
        "auto_delete": True,
    },
    "sports": {
        "text": (
            "<b>⚽ Sports Addon</b>\n\n"
            f'Get the addon from the <b>Sports</b> section:\n<a href="{ADDONS_SITE_URL}">Aperture Addons Website</a>'
        ),
        "video": "",
        "auto_delete": True,
    },
    "live": {
        "text": (
            "<b>📡 Live Addon (CloudStream)</b>\n\n"
            "Install addon from <b>phiser98</b> repo from the CloudStream website and go in the <b>Live</b> section to download any live addon."
        ),
        "video": "",
        "from_chat_id": TUTORIAL_CHAT_ID,
        "message_id": CLOUDSTREAM_TUTORIAL_MSG_ID,
        "auto_delete": True,
    },
}

HELP_ITEMS = {
    "addon": {
        "button": "🧩 Addon Setup",
        "text": (
            "<b>🧩 Addon Setup</b>\n\n"
            "• Check <b>Best Addons</b> for recommended providers:\n"
            f'<a href="{BEST_ADDONS_URL}">Aperture Addons List</a>\n\n'
            "<b>Tip:</b> Sometimes an addon won't load a stream on the first try — tap it a few times and it will load normally.\n\n"
            "Tap <b>🎬 Tutorial</b> in /help to watch the video walkthrough for adding an addon provider."
        ),
        "video": "",
        "auto_delete": True,
    },
    "best_addons": {
        "button": "⭐ Best Addons",
        "text": (
            "<b>⭐ Best Aperture Addons</b>\n\n"
            f'Browse the full list here:\n<a href="{BEST_ADDONS_URL}">Aperture Addons</a>\n\n'
            "<b>Tip:</b> Sometimes an addon won't load a stream on the first try — tap it a few times and it will load normally."
        ),
        "video": "",
        "auto_delete": True,
    },
    "tutorial": {
        "button": "🎬 Tutorial",
        "text": APERTURE_TUTORIAL_TEXT,
        "video": "",
        "from_chat_id": TUTORIAL_CHAT_ID,
        "message_id": APERTURE_TUTORIAL_MSG_ID,
        "auto_delete": True,
    },
}

BOT_COMMANDS = [
    {"command": "start", "description": "Menu"},
    {"command": "addons", "description": "Movies, Anime, Sports & Live addons"},
    {"command": "help", "description": "Addons, tutorials & help"},
    {"command": "guide", "description": "How to use Aperture"},
    {"command": "sync", "description": "Accounts & tracker sync"},
    {"command": "faq", "description": "FAQ & performance tips"},
    {"command": "bug", "description": "Report a bug"},
    {"command": "links", "description": "Download & official links"},
    {"command": "id", "description": "Your Telegram chat ID"},
]


# ==============================================================================
#  4. TEXTS
# ==============================================================================
HELP_TEXT = (
    "<b>📚 Help &amp; Tutorials</b>\n\n"
    "Pick a topic below (or send <code>/help addon</code>, <code>/help best_addons</code>, <code>/help tutorial</code>).\n\n"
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
    "Send your report like this:\n"
    "<code>/bug video crashes on Android TV</code>\n\n"
    "Helpful details:\n"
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


# ==============================================================================
#  5. HELPERS
# ==============================================================================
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


def is_admin_user(env, chat_id, user):
    admin_id = get_env(env, "ADMIN_CHAT_ID").strip()
    return bool(admin_id) and str(chat_id) == admin_id and str(user.get("id", "")) == admin_id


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


def get_kv(env):
    if isinstance(env, dict):
        return env.get("CLEANUP_KV")
    return getattr(env, "CLEANUP_KV", None)


async def reply(env, chat_id, text, reply_markup=None, fetch_fn=None, auto_delete=False):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    result = await call_telegram(env, "sendMessage", payload, fetch_fn=fetch_fn)
    if auto_delete and result.get("ok"):
        msg_id = (result.get("result") or {}).get("message_id")
        if msg_id:
            await schedule_delete(env, chat_id, msg_id)
    return result


async def edit_or_reply(env, chat_id, message_id, text, reply_markup=None, fetch_fn=None):
    if message_id:
        payload = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup
        edited = await call_telegram(env, "editMessageText", payload, fetch_fn=fetch_fn)
        desc = str(edited.get("description") or "").lower()
        if edited.get("ok") or "message is not modified" in desc:
            return edited
    return await reply(env, chat_id, text, reply_markup, fetch_fn=fetch_fn)


# ==============================================================================
#  6. HELP & MEDIA
# ==============================================================================
def build_help_menu():
    styles = ("primary", "success", None)
    rows = []
    buttons = []
    for idx, (key, item) in enumerate(HELP_ITEMS.items()):
        btn = {"text": item["button"], "callback_data": f"help:{key}"}
        style = styles[idx % len(styles)]
        if style:
            btn["style"] = style
        buttons.append(btn)
    for i in range(0, len(buttons), 2):
        rows.append(buttons[i : i + 2])
    rows.append([{"text": "⬅ Back to Menu", "callback_data": "menu"}])
    return {"inline_keyboard": rows}


async def send_media_or_text(env, chat_id, item, reply_markup, fetch_fn=None, source_msg_id=None):
    text = item.get("text", "")
    video_id = str(item.get("video") or "").strip()
    from_chat_id = item.get("from_chat_id")
    message_id = item.get("message_id")
    auto_delete = bool(item.get("auto_delete", False))

    # copyMessage (from_chat_id + message_id)
    if from_chat_id and message_id:
        copy_payload = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id,
        }
        if text and len(text) <= 1024:
            copy_payload["caption"] = text
            copy_payload["parse_mode"] = "HTML"
            copy_payload["reply_markup"] = reply_markup
            copied = await call_telegram(env, "copyMessage", copy_payload, fetch_fn=fetch_fn)
            if copied.get("ok"):
                if auto_delete:
                    msg_id = (copied.get("result") or {}).get("message_id")
                    if msg_id:
                        await schedule_delete(env, chat_id, msg_id)
                return
        else:
            copied = await call_telegram(env, "copyMessage", copy_payload, fetch_fn=fetch_fn)
            if copied.get("ok"):
                if auto_delete:
                    msg_id = (copied.get("result") or {}).get("message_id")
                    if msg_id:
                        await schedule_delete(env, chat_id, msg_id)
                await reply(env, chat_id, text, reply_markup, fetch_fn=fetch_fn, auto_delete=auto_delete)
                return

    # sendVideo (file_id)
    if video_id:
        if text and len(text) <= 1024:
            sent = await call_telegram(
                env,
                "sendVideo",
                {
                    "chat_id": chat_id,
                    "video": video_id,
                    "caption": text,
                    "parse_mode": "HTML",
                    "reply_markup": reply_markup,
                },
                fetch_fn=fetch_fn,
            )
            if sent.get("ok"):
                if auto_delete:
                    msg_id = (sent.get("result") or {}).get("message_id")
                    if msg_id:
                        await schedule_delete(env, chat_id, msg_id)
                return
        else:
            sent = await call_telegram(
                env,
                "sendVideo",
                {"chat_id": chat_id, "video": video_id},
                fetch_fn=fetch_fn,
            )
            if sent.get("ok"):
                if auto_delete:
                    msg_id = (sent.get("result") or {}).get("message_id")
                    if msg_id:
                        await schedule_delete(env, chat_id, msg_id)
                await reply(env, chat_id, text, reply_markup, fetch_fn=fetch_fn, auto_delete=auto_delete)
                return

    # text-only: edit in place when permanent, send separately when auto-deleting
    if not auto_delete and source_msg_id:
        await edit_or_reply(env, chat_id, source_msg_id, text, reply_markup, fetch_fn=fetch_fn)
    else:
        await reply(env, chat_id, text, reply_markup, fetch_fn=fetch_fn, auto_delete=auto_delete)


async def send_help_item(env, chat_id, key, fetch_fn=None, source_msg_id=None):
    item = HELP_ITEMS.get(key)
    if not item:
        await edit_or_reply(env, chat_id, source_msg_id, HELP_TEXT, build_help_menu(), fetch_fn=fetch_fn)
        return
    await send_media_or_text(env, chat_id, item, HELP_BACK_MENU, fetch_fn=fetch_fn, source_msg_id=source_msg_id)


# ==============================================================================
#  7. WEBHOOK
# ==============================================================================
async def ensure_webhook(env, request_url, force=False, fetch_fn=None):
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


# ==============================================================================
#  8. BUG REPORTS & ADMIN
# ==============================================================================
async def send_bug_prompt(env, chat_id, fetch_fn=None, source_msg_id=None):
    await edit_or_reply(
        env,
        chat_id,
        source_msg_id,
        BUG_PROMPT_TEXT,
        reply_markup={"inline_keyboard": [[{"text": "⬅ Back to Menu", "callback_data": "menu"}]]},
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
    if not is_admin_user(env, chat_id, user):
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
        await reply(env, chat_id, f"✅ Sent to <code>{escape(target_id)}</code>.", fetch_fn=fetch_fn, auto_delete=False)
    else:
        await reply(env, chat_id, f"⚠️ Failed to send to <code>{escape(target_id)}</code>.", fetch_fn=fetch_fn, auto_delete=False)


# ==============================================================================
#  9. HANDLERS
# ==============================================================================
async def handle_button_click(query, env, fetch_fn=None):
    msg = query.get("message") or {}
    chat_id = (msg.get("chat") or {}).get("id")
    if not chat_id:
        return

    # Only edit in place if the clicked message is a text message (not a video)
    source_msg_id = msg.get("message_id") if msg.get("text") else None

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
    if data == "menu":
        await edit_or_reply(env, chat_id, source_msg_id, "Aperture helper bot — pick a topic below:", MAIN_MENU, fetch_fn=fetch_fn)
    elif data == "addons":
        await edit_or_reply(env, chat_id, source_msg_id, "<b>🧩 Choose Addon Category</b>", ADDONS_MENU, fetch_fn=fetch_fn)
    elif data in ("addons:movies", "addons:anime"):
        label = "Movies" if data.endswith("movies") else "Anime"
        await edit_or_reply(env, chat_id, source_msg_id, f"<b>{label} Addons</b>\n\nChoose a provider:", PROVIDER_MENU, fetch_fn=fetch_fn)
    elif data == "addons:manga":
        await edit_or_reply(env, chat_id, source_msg_id, "<b>📖 Manga Addons</b>\n\nSoon.", ADDONS_BACK_MENU, fetch_fn=fetch_fn)
    elif data == "addons:novel":
        await edit_or_reply(env, chat_id, source_msg_id, "<b>📚 Novel Addons</b>\n\nSoon.", ADDONS_BACK_MENU, fetch_fn=fetch_fn)
    elif data in ("addons:sports", "addons:live"):
        key = data.split(":", 1)[1]
        await send_media_or_text(env, chat_id, ADDON_GUIDES[key], ADDONS_BACK_MENU, fetch_fn=fetch_fn, source_msg_id=source_msg_id)
    elif data.startswith("provider:"):
        key = data.split(":", 1)[1]
        guide = ADDON_GUIDES.get(key)
        if guide:
            await send_media_or_text(env, chat_id, guide, ADDONS_BACK_MENU, fetch_fn=fetch_fn, source_msg_id=source_msg_id)
        else:
            await edit_or_reply(env, chat_id, source_msg_id, "<b>🧩 Choose Addon Category</b>", ADDONS_MENU, fetch_fn=fetch_fn)
    elif data == "help":
        await edit_or_reply(env, chat_id, source_msg_id, HELP_TEXT, build_help_menu(), fetch_fn=fetch_fn)
    elif data.startswith("help:"):
        await send_help_item(env, chat_id, data.split(":", 1)[1], fetch_fn=fetch_fn, source_msg_id=source_msg_id)
    elif data == "bug":
        await send_bug_prompt(env, chat_id, fetch_fn=fetch_fn, source_msg_id=source_msg_id)
    else:
        await edit_or_reply(env, chat_id, source_msg_id, pages.get(data, HELP_TEXT), MAIN_MENU, fetch_fn=fetch_fn)


async def handle_message(message, env, fetch_fn=None):
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    user = message.get("from") or {}
    if not chat_id:
        return

    # admin video -> file_id / channel msg info
    media = message.get("video") or message.get("animation")
    if media and chat.get("type") == "private" and is_admin_user(env, chat_id, user):
        file_id = media.get("file_id", "")
        if file_id:
            lines = [
                "<b>🎥 Video file_id</b>",
                f"<code>{escape(file_id)}</code>",
                "",
                'Paste it into <code>"video": "..."</code> inside <code>HELP_ITEMS</code> in <code>worker.py</code>.',
            ]
            origin = message.get("forward_origin") or {}
            fwd_chat = origin.get("chat") or message.get("forward_from_chat") or {}
            fwd_msg_id = origin.get("message_id") or message.get("forward_from_message_id")
            if fwd_chat.get("id") and fwd_msg_id:
                lines.extend(
                    [
                        "",
                        "<b>Or copy from channel:</b>",
                        f'<code>"from_chat_id": "{escape(fwd_chat["id"])}", "message_id": {int(fwd_msg_id)}</code>',
                    ]
                )
            await reply(env, chat_id, "\n".join(lines), fetch_fn=fetch_fn, auto_delete=False)
        return

    text = (message.get("text") or "").strip()
    if not text:
        return

    parts = text.split()
    command = parts[0].lower().split("@")[0]
    args = parts[1:]
    args_text = text[len(parts[0]):].strip()

    if command == "/start":
        name = escape(user.get("first_name") or "there")
        welcome = f"<b>👋 Hi {name}!</b>\nAperture helper bot — pick a topic below or send /help."
        await reply(env, chat_id, welcome, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/addons":
        await reply(env, chat_id, "<b>🧩 Choose Addon Category</b>", ADDONS_MENU, fetch_fn=fetch_fn)
    elif command == "/help":
        topic = args[0].lower() if args else ""
        if topic in HELP_ITEMS:
            await send_help_item(env, chat_id, topic, fetch_fn=fetch_fn)
        else:
            await reply(env, chat_id, HELP_TEXT, build_help_menu(), fetch_fn=fetch_fn)
    elif command == "/guide":
        await reply(env, chat_id, GUIDE_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/sync":
        await reply(env, chat_id, SYNC_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/faq":
        await reply(env, chat_id, FAQ_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/links":
        await reply(env, chat_id, LINKS_TEXT, MAIN_MENU, fetch_fn=fetch_fn)
    elif command == "/id":
        await reply(env, chat_id, f"Chat ID: <code>{escape(chat_id)}</code>", fetch_fn=fetch_fn, auto_delete=False)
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


# ==============================================================================
#  10. AUTO-DELETE (10 MIN)
# ==============================================================================
async def schedule_delete(env, chat_id, message_id):
    kv = get_kv(env)
    if kv is None or not chat_id or not message_id:
        return
    try:
        raw = await kv.get(DELETE_QUEUE_KEY)
        queue = json.loads(raw) if raw else []
        if not isinstance(queue, list):
            queue = []
        queue.append(
            {
                "chat_id": chat_id,
                "message_id": int(message_id),
                "delete_at": int(time.time()) + AUTO_DELETE_SECONDS,
            }
        )
        if len(queue) > MAX_DELETE_QUEUE:
            queue = queue[-MAX_DELETE_QUEUE:]
        await kv.put(DELETE_QUEUE_KEY, json.dumps(queue))
    except Exception as err:
        print(f"Queue delete error: {err}")


async def process_delete_queue(env, fetch_fn=None):
    kv = get_kv(env)
    if kv is None:
        return {"deleted": 0, "remaining": 0}
    try:
        raw = await kv.get(DELETE_QUEUE_KEY)
        queue = json.loads(raw) if raw else []
        if not isinstance(queue, list) or not queue:
            return {"deleted": 0, "remaining": 0}

        now = int(time.time())
        due = []
        keep = []
        for item in queue:
            if isinstance(item, dict) and item.get("delete_at", 0) <= now:
                due.append(item)
            else:
                keep.append(item)

        if not due:
            return {"deleted": 0, "remaining": len(keep)}

        deleted = 0
        for item in due:
            res = await call_telegram(
                env,
                "deleteMessage",
                {"chat_id": item["chat_id"], "message_id": item["message_id"]},
                fetch_fn=fetch_fn,
            )
            if res.get("ok"):
                deleted += 1

        await kv.put(DELETE_QUEUE_KEY, json.dumps(keep))
        return {"deleted": deleted, "remaining": len(keep)}
    except Exception as err:
        print(f"Process delete queue error: {err}")
        return {"deleted": 0, "remaining": 0}


# ==============================================================================
#  11. ENTRYPOINT
# ==============================================================================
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
                    "auto_delete": bool(get_kv(self.env)),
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

    async def scheduled(self, controller=None, env=None, ctx=None):
        await process_delete_queue(env or self.env)
