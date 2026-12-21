import html
import json
import os
import re
import threading
import telebot
from telebot.types import (
    BotCommand,
    InlineKeyboardMarkup as _BaseInlineKeyboardMarkup,
    InlineKeyboardButton,
    MenuButtonCommands,
)
import cloudscraper


class InlineKeyboardMarkup(_BaseInlineKeyboardMarkup):
    """لوحة أزرار تلوّن الصفوف تلقائياً (success = أخضر ، danger = أحمر):
    - القوائم العادية: صف أخضر ثم صف أحمر بالتناوب.
    - القائمة الرئيسية فقط (by_size=True): الزر الكبير أحمر واللي جنب بعض أخضر."""

    ROW_STYLES = ("success", "danger")
    by_size = False

    def to_dict(self):
        data = super().to_dict()
        for i, row in enumerate(data.get("inline_keyboard", [])):
            if self.by_size:
                style = "danger" if len(row) == 1 else "success"
            else:
                style = self.ROW_STYLES[i % len(self.ROW_STYLES)]
            for button in row:
                button["style"] = style
        return data

# ضع التوكن في متغير بيئة BOT_TOKEN (لا تكتبه داخل الكود)
TOKEN = "9175320068:AAF9xmDKD5t4lc-Yh2QC4KrmPb2lTo8-xKY"
CHAT_ID = 8507769505

SEARCH_BTN_TEXT = "🔍 البحث بالذكاء الاصطناعي"
HELP_BTN_TEXT = "ℹ️ شرح بوت"
REPORT_BTN_TEXT = "📩 إرسال بلاغ"
HACKS_BTN_TEXT = "🎮 هاكات روبلوكس"
SCRIPTS_BTN_TEXT = "🛠 سكربتات مفيدة"
NSCRIPTS_BTN_TEXT = "📂 سكربتات"
CODES_BTN_TEXT = "🗒️ أكواد مابات"
BYPASS_BTN_TEXT = "🔓 تجاوز مفتاح دلتا"

# إعدادات خدمة التجاوز
BYPASS_SITE = "https://x1ink.xyz/"
# عنوان الطلب الفعلي الذي يرسله الموقع عند الضغط على "تجاوز"
# (يظهر في المتصفح: F12 ← Network). اتركه فارغاً = الزر غير مفعّل بعد.
BYPASS_API_URL = ""
# اسم الحقل الذي يحمل الرابط في ذلك الطلب
BYPASS_API_FIELD = "url"

# السكربتات المفيدة: (المفتاح، نص الزر، محتوى السكربت)
# الترتيب هنا هو نفس ترتيب الأزرار في القائمة (زرّان في كل صف)
USEFUL_SCRIPTS = [
    ("fly", "✈️ طيران",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/MrLamon/MLamon-Hub/refs/heads/main/Protected_8230641029096510.txt"))()'),
    ("emotes", "💃 رقصات",
     'loadstring(game:HttpGet("https://rawscripts.net/raw/Universal-Script-Free-All-Emotes-102066"))()'),
    ("aimbot", "🎯 إيم بوت",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/HomeMadeScripts/Camlock-aimlock/main/obf_Wxr6QgzF76G1y2Ch77KN4Zt5Nz0A6GIl61gitv3mRR2t3V103al5d0g26s4KY04r.lua.txt"))()'),
    ("esp", "🔍 كشف اللاعب",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/PETRy-com44/esp/refs/heads/main/obfuscated_script-1770935415752.lua.txt"))()'),
    ("autoclick", "🖱 أوتو كليكر",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/as6cd0/SP_Hub/refs/heads/main/AutoClicker"))()'),
    ("speed", "⚡ سرعة",
     'loadstring(game:HttpGet("https://pastebin.com/raw/0m52kRnj"))()'),
    ("nav", "🚶 التنقّل",
     "loadstring(game:HttpGet('https://raw.githubusercontent.com/Ndora1/Ndora1/main/Nokies'))()"),
    ("lock", "🔒 القفل",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/Sector9922/SECTOR-SHIFT-LOCK/main/SECTOR%20SHIFT%20LOCK"))()'),
    ("grief", "💥 التخريب",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/VR7ss/OMK/refs/heads/main/VR7-ON-TOP"))()'),
    ("gravity", "🌌 الجاذبية",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/MrLamon/MLamon-Hub/refs/heads/main/Gravity-MLamon-Hub.txt"))()'),
]
USEFUL_SCRIPTS_MAP = {key: (label, code) for key, label, code in USEFUL_SCRIPTS}

# ─────────────────────────────────────────────
# قائمة "📂 سكربتات" (الجديدة)
# كل عنصر إما سكربت (code) أو قائمة داخلية (children)
# حقول اختيارية: note (سطر تحت الاسم) ، features (ميزات تظهر كاقتباس)
# ─────────────────────────────────────────────
NEW_SCRIPTS_MENU = [
    {
        "key": "dhaban",
        "label": "صيد الضبان🦎",
        "code": 'loadstring(game:HttpGet("https://flowauth.net/v1/loaders/6e81bb069d9f81d19b73522a5d72c007.lua"))()',
    },
    {
        "key": "bloxfruit",
        "label": "بلوكس فروت | BloxFruit 🔥",
        "children": [
            {
                "key": "bf_gravity",
                "label": "سكربت : جرافيتي 🔥",
                "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/Dev-GravityHub/BloxFruit/refs/heads/main/Main.lua"))()',
            },
            {
                "key": "bf_quantum",
                "label": "سكربت : كوانتنامو 🔥",
                "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/flazhy/QuantumOnyx/refs/heads/main/QuantumOnyx.lua"))()',
            },
            {
                "key": "bf_hoho",
                "label": "سكربت : هوهو 🔥",
                "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/acsu123/HOHO_H/main/Loading_UI"))()',
            },
        ],
    },
    {
        "key": "dandy",
        "label": "سكربت: داندي وورلد 🔥",
        "note": "🔑 بدون مفتاح ❌",
        "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/Team-Noxious/Roblox/refs/heads/main/Loader.lua"))({load = "BSGUI", fix = false})',
    },
    {
        "key": "mvs",
        "label": "سكربت: Murderers VS Sheriffs قوي 💪",
        "note": "🔑 دون مفتاح ❌",
        "code": 'loadstring(game:HttpGet("https://scriptblox.com/raw/MVSD-or-Murderers-VS-Sheriffs-Duels-Mono-hub-231267"))()',
    },
    {
        "key": "brookhaven",
        "label": "سكربت: Brookhaven",
        "note": "🔑 دون مفتاح ❌",
        "code": 'loadstring(game:HttpGet("https://pastefy.app/4ijbVM3c/raw", true))()',
    },
    {
        "key": "kinglegacy",
        "label": "سكربت: King Legacy",
        "note": "🔑 دون مفتاح ❌",
        "features": [
            "· فارم المستوى تلقائيًا",
            "· فارم المواد تلقائيًا",
            "· فارم الحلويات تلقائيًا",
            "· فارم الزعماء تلقائيًا",
            "· أحداث تلقائية",
            "· استخدام المهارات تلقائيًا",
            "· إحصائيات تلقائية",
            "· قتل اللاعبين تلقائيًا",
            "· شراء الفواكه تلقائيًا",
            "· شراء المفاتيح تلقائيًا",
            "· انتقالات آنية",
            "· إي إس بي [اللاعبين، فاكهة الشيطان، سفينة الأشباح والجزيرة]",
        ],
        "code": 'loadstring(game:HttpGet("http://luminon.top/loader.lua"))()',
    },
]

# خرائط للبحث السريع: مفتاح السكربت ← العنصر ، ومفتاح القائمة ← (العنصر)
NEW_SCRIPTS_BY_KEY = {}
NEW_FOLDERS_BY_KEY = {}
for _item in NEW_SCRIPTS_MENU:
    if "children" in _item:
        NEW_FOLDERS_BY_KEY[_item["key"]] = _item
        for _child in _item["children"]:
            NEW_SCRIPTS_BY_KEY[_child["key"]] = _child
    else:
        NEW_SCRIPTS_BY_KEY[_item["key"]] = _item

# ─────────────────────────────────────────────
# قائمة "🗒️ أكواد مابات": كل عنصر = (المفتاح، نص الزر، العنوان، الأكواد، سطر الختام)
# كل كود يظهر لحاله، وبالضغط عليه في تيليجرام ينسخ مباشرة
# ─────────────────────────────────────────────
MAP_CODES = [
    {
        "key": "bf",
        "label": "Blox Fruit | بلوكس فروت  🔥",
        "title": "أكواد بلوكس فروت :-)",
        "codes": [
            "1LOSTADMIN",
            "ADMINFIGHT",
            "GIFTING_HOURS",
            "Sub2Fer999",
            "Enyu_is_Pro",
            "JCWK",
            "MagicBUS",
            "KittGaming",
            "Sub2CaptainMaui",
            "ADMIN_STRENGTH",
            "DRAGONABUSE",
            "NOOB2PRO",
            "DEVSCOOKING",
        ],
        "footer": "اي كود تضغط عليه ينسخ مباشرةً ❕",
    },
    {
        "key": "dandy",
        "label": "داندي وورلد | dandy World 🔥",
        "title": "أكواد داندي وورلد :-)",
        "codes": ["ACHOR"],
        "footer": "أي كود تضغط عليه ينسخ مباشرةً❕",
    },
    {
        "key": "n99",
        "label": "99 ليلة في الغابة 🔥",
        "title": "كل الاكواد شغاله 🌞",
        "codes": ["awardwinner_yay", "forestwakesup26"],
        "footer": "أي كود تكبس عليه ينتسخ عندك فورا ❕",
    },
]
MAP_CODES_BY_KEY = {item["key"]: item for item in MAP_CODES}

HACKS_LINKS = [
    ("Delta Executor", "https://delta-executor.com/download/"),
    ("Codex Executor", "https://codexexecutor.net/android/"),
    ("Arceus X", "https://arceusx.com/"),
]

REPORT_PROMPT = (
    "📩 <b>إرسال بلاغ</b>\n\n"
    "اكتب البلاغ الذي تريد إرساله للإدارة:"
)

HELP_TEXT = (
    "ℹ️ <b>شرح بوت هاكات و سكربتات PX</b>\n\n"
    "🎮 <b>مرحباً بك في بوت PX!</b>\n"
    "بوت يساعدك في البحث عن صفحات السكربتات والاطلاع على معلوماتها.\n\n"
    "🔎 <b>البحث:</b>\n"
    "اضغط البحث بالذكاء الاصطناعي، ثم اكتب اسم اللعبة أو الماب.\n\n"
    "📄 <b>النتائج:</b>\n"
    "ستظهر النتائج على شكل أزرار. اختر أي نتيجة لعرض صورتها ومعلوماتها.\n\n"
    "🏅 <b>تقييم المجتمع:</b>\n"
    "يمكنك مشاهدة الإعجابات وعدم الإعجاب ومؤشرات تقييم المستخدمين إذا توفرت.\n\n"
    "⭐ <b>التقييمات:</b>\n"
    "يمكنك تقييم البوت من نجمة إلى خمس نجوم.\n\n"
    "⚠️ <b>تنبيه:</b>\n"
    "تقييمات المجتمع لا تضمن سلامة السكربتات أو موثوقيتها التقنية.\n\n"
    "━━━━━━━━━━━━━━\n"
    "📞 الدعم: @DX_QI\n"
    "بوت هاكات و سكربتات PX"
)

bot = telebot.TeleBot(TOKEN)
bot.remove_webhook()


# حذف تلقائي لكل رسائل البوت (نصوص، صور، ملفات، وردود reply) بعد 20 دقيقة
# بشرط تكون مرسلة في قروب/سوبر قروب. في الخاص ما تنحذف أي رسالة.
def _auto_delete_in_groups(original):
    def wrapper(*args, **kwargs):
        sent = original(*args, **kwargs)
        try:
            chat = getattr(sent, "chat", None)
            if chat is not None and chat.type in ("group", "supergroup"):
                schedule_delete(chat.id, sent.message_id)
        except Exception:
            pass
        return sent

    return wrapper


for _method_name in ("send_message", "send_photo", "send_document"):
    setattr(bot, _method_name, _auto_delete_in_groups(getattr(bot, _method_name)))

scraper = cloudscraper.create_scraper(
    browser={"browser": "chrome", "platform": "windows", "desktop": True}
)

user_results = {}
script_payload_cache = {}
search_mode = set()  # المستخدمون الذين ضغطوا زر البحث وينتظرون إدخال الاسم
report_mode = set()  # المستخدمون الذين ضغطوا زر البلاغ وينتظرون كتابة البلاغ
bypass_mode = set()  # المستخدمون الذين ضغطوا زر تجاوز مفتاح دلتا وينتظرون إرسال الرابط


# ─────────────────────────────────────────────
# إشعار المستخدم الجديد: يصلك إشعار مرة واحدة فقط عند أول استخدام للبوت
# (يُحفظ الآيديات في ملف users.json بجانب الكود)
# ─────────────────────────────────────────────
USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")
_users_lock = threading.Lock()


def _load_known_users():
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return set(int(x) for x in json.load(f))
    except Exception:
        return set()


known_users = _load_known_users()


def _save_known_users():
    try:
        tmp_path = USERS_FILE + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(sorted(known_users), f)
        os.replace(tmp_path, USERS_FILE)
    except Exception as e:
        print(f"تعذر حفظ قائمة المستخدمين: {e}")


def notify_new_user(user):
    """إذا كان المستخدم جديداً: يسجّله ويرسل لك إشعاراً (الآيدي + الاسم + اليوزر)."""
    if not user or getattr(user, "is_bot", False):
        return
    uid = user.id
    if uid == CHAT_ID:
        return

    with _users_lock:
        if uid in known_users:
            return
        known_users.add(uid)
        _save_known_users()

    full_name = html.escape(
        " ".join(filter(None, [user.first_name, getattr(user, "last_name", None)]))
        or "غير معروف"
    )
    username = f"@{html.escape(user.username)}" if user.username else "لا يوجد"

    text = (
        "🆕 <b>مستخدم جديد دخل البوت</b>\n\n"
        f"🆔 <b>الآيدي:</b> <code>{uid}</code>\n"
        f"👤 <b>اسم الحساب:</b> {full_name}\n"
        f"🔗 <b>اليوزر:</b> {username}\n"
        f"👥 <b>عدد المستخدمين:</b> {len(known_users)}"
    )

    def _send():
        try:
            bot.send_message(CHAT_ID, text, parse_mode="HTML")
        except Exception:
            pass

    # نرسل الإشعار في خيط منفصل حتى لا يؤخر رد البوت على المستخدم
    threading.Thread(target=_send, daemon=True).start()


# نلتقط كل تحديث (رسالة أو ضغطة زر) قبل معالجته، فيشمل أي طريقة يستخدم بها المستخدم البوت
_original_process_new_updates = bot.process_new_updates


def _process_new_updates_with_tracking(updates):
    for update in updates:
        try:
            if getattr(update, "message", None):
                notify_new_user(update.message.from_user)
            elif getattr(update, "callback_query", None):
                notify_new_user(update.callback_query.from_user)
        except Exception:
            pass
    _original_process_new_updates(updates)


bot.process_new_updates = _process_new_updates_with_tracking


def main_menu_markup():
    # الترتيب (من اليمين لليسار في واجهة عربية):
    # صف 1: سكربتات | هاكات   صف 2: البحث   صف 3: الشرح | سكربتات مفيدة   صف 4: البلاغ
    markup = InlineKeyboardMarkup()
    markup.by_size = True  # القائمة الرئيسية فقط: الكبير أحمر واللي جنب بعض أخضر
    markup.row(
        InlineKeyboardButton(NSCRIPTS_BTN_TEXT, callback_data="menu_nscripts"),
        InlineKeyboardButton(HACKS_BTN_TEXT, callback_data="menu_hacks"),
    )
    markup.row(InlineKeyboardButton(SEARCH_BTN_TEXT, callback_data="menu_search"))
    markup.row(InlineKeyboardButton(CODES_BTN_TEXT, callback_data="menu_codes"))
    markup.row(
        InlineKeyboardButton(HELP_BTN_TEXT, callback_data="menu_help"),
        InlineKeyboardButton(SCRIPTS_BTN_TEXT, callback_data="menu_scripts"),
    )
    markup.row(InlineKeyboardButton(REPORT_BTN_TEXT, callback_data="menu_report"))
    return markup


def notify_startup():
    if not CHAT_ID:
        return
    try:
        bot.send_message(
            CHAT_ID,
            "✅ <b>تم تشغيل البوت بنجاح على السيرفر!</b>",
            parse_mode="HTML",
        )
    except Exception:
        pass


def build_image_url(item):
    game_obj = item.get("game") if isinstance(item.get("game"), dict) else {}
    raw_img = str(game_obj.get("imageUrl") or item.get("image") or "").strip()
    if raw_img.startswith("/"):
        return f"https://scriptblox.com{raw_img}"
    if raw_img.startswith("http://") or raw_img.startswith("https://"):
        return raw_img
    return ""


def forward_report(message):
    """يرسل البلاغ إلى CHAT_ID مع بيانات المرسل."""
    user = message.from_user
    uid = user.id if user else message.chat.id
    full_name = html.escape(
        " ".join(filter(None, [getattr(user, "first_name", None), getattr(user, "last_name", None)]))
        or "غير معروف"
    )
    username = f"@{user.username}" if user and user.username else "لا يوجد"

    header = (
        "📩 <b>بلاغ جديد</b>\n\n"
        f"👤 <b>الاسم:</b> {full_name}\n"
        f"🔗 <b>اليوزر:</b> {html.escape(username)}\n"
        f"🆔 <b>الآيدي:</b> <code>{uid}</code>"
    )

    try:
        if message.content_type == "text":
            body = html.escape((message.text or "")[:3000])
            bot.send_message(
                CHAT_ID,
                f"{header}\n\n📝 <b>البلاغ:</b>\n{body}",
                parse_mode="HTML",
            )
        else:
            bot.send_message(CHAT_ID, header, parse_mode="HTML")
            bot.copy_message(CHAT_ID, message.chat.id, message.message_id)
        report_mode.discard(uid)
        bot.reply_to(
            message,
            "✅ تم إرسال بلاغك للإدارة، شكراً لك.",
            reply_markup=main_menu_markup(),
        )
    except Exception:
        bot.reply_to(message, "⚠️ تعذر إرسال البلاغ، حاول مرة أخرى لاحقاً.")


SEARCH_TTL_SECONDS = 20 * 60  # أي رسالة يرسلها البوت في القروب تختفي لحالها بعد 20 دقيقة


def schedule_delete(chat_id, message_id, delay=SEARCH_TTL_SECONDS):
    """يحذف الرسالة تلقائياً بعد المدة المحددة (لا يسبب خطأ إذا انحذفت قبلها)."""

    def _delete():
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass

    timer = threading.Timer(delay, _delete)
    timer.daemon = True
    timer.start()


def send_script_card(chat_id, user_id, index, message_id=None):
    scripts = user_results.get(user_id, [])
    if not scripts or index < 0 or index >= len(scripts):
        return

    item = scripts[index] if isinstance(scripts[index], dict) else {}
    title = html.escape(str(item.get("title") or "بدون عنوان"))
    game_obj = item.get("game") if isinstance(item.get("game"), dict) else {}
    game_name = html.escape(str(game_obj.get("name") or "عام"))
    has_key = "نعم 🔑" if item.get("key") else "لا 🔓"
    verified = "نعم ✅" if item.get("verified") else "لا ❌"
    views = item.get("views", 0)
    created_at = html.escape(str(item.get("createdAt") or "")[:10])
    raw_code = str(item.get("script") or "لا يوجد كود متاح")

    payload_key = f"{user_id}_{index}"
    script_payload_cache[payload_key] = {
        "title": str(item.get("title") or "script"),
        "script": raw_code,
    }

    short_code = (
        raw_code
        if len(raw_code) <= 1800
        else raw_code[:1800] + "\n-- ... (باقي السكربت في زر نسخ السكربت)"
    )
    escaped_code = html.escape(short_code)

    card_text = (
        f"🔹 <b>العنوان:</b> {title}\n"
        f"🎮 <b>الماب:</b> {game_name}\n"
        f"🔐 <b>نظام مفاتيح:</b> {has_key}\n"
        f"✅ <b>تم التحقق:</b> {verified}\n"
        f"👁 <b>مشاهدات:</b> {views}\n"
        f"🕒 <b>تاريخ النشر:</b> {created_at}\n"
        f"📄 <b>النتيجة:</b> {index + 1} من {len(scripts)}\n\n"
        f"📜 <b>السكربت:</b>\n"
        f'<pre><code class="language-lua">{escaped_code}</code></pre>'
    )

    image_url = build_image_url(item)

    markup = InlineKeyboardMarkup(row_width=2)
    nav_row = []
    if index > 0:
        nav_row.append(
            InlineKeyboardButton("➡️ رجوع", callback_data=f"card_nav_{index - 1}")
        )
    if index < len(scripts) - 1:
        nav_row.append(
            InlineKeyboardButton("⬅️ التالي", callback_data=f"card_nav_{index + 1}")
        )
    if nav_row:
        markup.add(*nav_row)

    markup.add(
        InlineKeyboardButton("📋 نسخ السكربت", callback_data=f"card_copy_{payload_key}")
    )
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))

    if message_id:
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass

    if image_url:
        try:
            bot.send_photo(
                chat_id,
                image_url,
                caption=card_text[:1024],
                reply_markup=markup,
                parse_mode="HTML",
            )
            return
        except Exception:
            pass

    bot.send_message(
        chat_id,
        card_text,
        reply_markup=markup,
        parse_mode="HTML",
        disable_web_page_preview=True,
    )


def bypass_link(link):
    """يرسل الرابط لموقع التجاوز ويرجع النتيجة كنص."""
    if not BYPASS_API_URL:
        raise RuntimeError("not_configured")

    response = scraper.post(
        BYPASS_API_URL,
        data={BYPASS_API_FIELD: link},
        headers={"Accept": "application/json", "Referer": BYPASS_SITE},
        timeout=45,
    )
    response.raise_for_status()

    candidate = ""
    try:
        data = response.json()
    except ValueError:
        data = None

    if isinstance(data, dict):
        for field in ("result", "bypassed", "key", "url", "link", "destination"):
            value = data.get(field)
            if isinstance(value, str) and value.strip():
                candidate = value.strip()
                break
    elif data is None:
        candidate = response.text.strip()

    if not candidate:
        raise RuntimeError("empty_result")
    return candidate[:1000]


def handle_bypass_request(message, uid):
    # نبحث عن أول رابط في الرسالة (الروابط الطويلة مقبولة حتى 4000 حرف)
    match = re.search(r"https?://\S{4,}", message.text or "")
    if not match or len(match.group(0)) > 4000:
        bot.reply_to(message, "⚠️ أرسل رابطاً صحيحاً يبدأ بـ https://")
        return
    link = match.group(0)

    bypass_mode.discard(uid)
    wait_msg = bot.reply_to(message, "⏳ جاري تجاوز الرابط، انتظر قليلاً...")

    try:
        result = bypass_link(link)
        text = f"✅ <b>تم التجاوز</b>\n\n<code>{html.escape(result)}</code>"
    except RuntimeError as e:
        if str(e) == "not_configured":
            text = "⚠️ هذه الخدمة غير مفعّلة حالياً."
        else:
            text = "❌ لم يرجع الموقع نتيجة، تأكد من الرابط وحاول لاحقاً."
    except Exception:
        text = "❌ تعذر الاتصال بالموقع، حاول لاحقاً."

    bot.edit_message_text(
        text,
        chat_id=message.chat.id,
        message_id=wait_msg.message_id,
        parse_mode="HTML",
        reply_markup=main_menu_markup(),
    )


@bot.message_handler(commands=["start"])
def send_welcome(message):
    uid = message.from_user.id if message.from_user else message.chat.id
    search_mode.discard(uid)
    report_mode.discard(uid)
    bypass_mode.discard(uid)

    user = message.from_user
    name = html.escape(user.first_name) if user and user.first_name else "عزيزي المستخدم"

    welcome_text = (
        f"🎮 <b>مرحباً بك {name}</b>\n\n\n"
        "من خلال هذا البوت يمكنك الوصول إلى:\n\n"
        "➤ سكربتات وأدوات للمابات\n"
        "➤ البحث عن السكربتات بسهولة\n"
        "➤ أدوات وأوامر مفيدة\n"
        "➤ أقسام متنوعة وسهلة الاستخدام\n\n"
        "شكراً لك على استخدام البوت.\n\n"
        "━━━━━━━━━━━━━━\n"
        "📌 سبحان الله والحمد لله\n"
        "📞 الدعم: @DX_QI"
    )

    bot.send_message(
        message.chat.id,
        welcome_text,
        parse_mode="HTML",
        reply_markup=main_menu_markup(),
    )


@bot.message_handler(func=lambda message: True)
def search_scriptblox(message):
    uid = message.from_user.id if message.from_user else message.chat.id
    query = (message.text or "").strip()
    if not query or query.startswith("/"):
        return

    # وضع تجاوز مفتاح دلتا: الرسالة المتوقعة هي الرابط
    if uid in bypass_mode:
        handle_bypass_request(message, uid)
        return

    # وضع البلاغ: أي رسالة يرسلها المستخدم تذهب للإدارة
    if uid in report_mode:
        forward_report(message)
        return

    # كلمة "سكربتات" تفتح قائمة السكربتات مباشرة (نفس زر 📂 سكربتات)
    if query == "سكربتات":
        search_mode.discard(uid)
        bot.send_message(
            message.chat.id,
            "📂 <b>سكربتات</b>\n\nاختر السكربت:",
            parse_mode="HTML",
            reply_markup=new_scripts_markup(NEW_SCRIPTS_MENU),
        )
        return

    # بحث سريع بدون زر: اكتب "بحث" واسم الماب في نفس الرسالة (مثال: بحث Blox Fruits)
    quick = re.match(r"^\s*بحث(?:\s+(.+))?$", query, re.S)
    if quick:
        quick_query = (quick.group(1) or "").strip()
        if not quick_query:
            # كتب "بحث" لوحدها بدون اسم: نطلب منه يكتبها بنفس الرسالة، ولا ننتظر رسالة ثانية
            bot.reply_to(
                message,
                "✍️ اكتب كلمة «بحث» واسم الماب في نفس الرسالة، مثال:\nبحث Blox Fruits",
            )
            return
        query = quick_query
        search_mode.add(uid)

    # إذا لم يضغط المستخدم زر البحث، نعرض له الزر
    if uid not in search_mode:
        # في القروب: نتجاهل الرسائل العادية بصمت (نرد فقط على "بحث" و"سكربتات")
        if message.chat.type in ("group", "supergroup"):
            return
        bot.send_message(
            message.chat.id,
            "اضغط على الزر أولاً لبدء البحث 👇",
            reply_markup=main_menu_markup(),
        )
        return

    wait_msg = bot.reply_to(message, "🔍 جاري البحث في ScriptBlox...")

    endpoints = [
        ("https://scriptblox.com/api/script/search", {"q": query, "max": 10}),
        ("https://scriptblox-api-proxy.vercel.app/api/search", {"q": query}),
    ]

    headers = {"Accept": "application/json"}
    data = None
    last_error = ""

    for url, params in endpoints:
        try:
            response = scraper.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()

            if response.text.strip().startswith("{"):
                data = response.json()
                break
            else:
                last_error = f"رد غير صالح من {url}"
        except Exception as e:
            last_error = str(e)
            continue

    if not isinstance(data, dict):
        bot.edit_message_text(
            f"⚠️ تعذر جلب البيانات.\nالسبب: <code>{html.escape(last_error[:300])}</code>",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            parse_mode="HTML",
            reply_markup=main_menu_markup(),
        )
        return

    result_obj = data.get("result") if isinstance(data.get("result"), dict) else {}
    scripts = (
        result_obj.get("scripts") if isinstance(result_obj.get("scripts"), list) else []
    )
    valid_scripts = [s for s in scripts if isinstance(s, dict)]

    if not valid_scripts:
        bot.edit_message_text(
            "❌ لم أجد أي سكربتات مطابقة لبحثك.",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            reply_markup=main_menu_markup(),
        )
        return

    user_results[uid] = valid_scripts
    search_mode.discard(uid)
    try:
        bot.delete_message(message.chat.id, wait_msg.message_id)
    except Exception:
        pass

    send_script_card(message.chat.id, uid, 0)


@bot.message_handler(
    content_types=["photo", "video", "document", "voice", "audio", "video_note", "sticker"],
    func=lambda message: (message.from_user.id if message.from_user else message.chat.id)
    in report_mode,
)
def report_media(message):
    forward_report(message)


@bot.callback_query_handler(func=lambda call: call.data == "menu_search")
def handle_menu_search(call):
    uid = call.from_user.id if call.from_user else call.message.chat.id
    search_mode.add(uid)
    report_mode.discard(uid)
    bypass_mode.discard(uid)
    bot.send_message(
        call.message.chat.id,
        "🔍 أرسل الآن اسم الماب أو السكربت بالإنجليزية         (مثل Blox Fruits) وسأجلبه لك فوراً.",
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_report")
def handle_menu_report(call):
    uid = call.from_user.id if call.from_user else call.message.chat.id
    report_mode.add(uid)
    search_mode.discard(uid)
    bypass_mode.discard(uid)
    bot.send_message(call.message.chat.id, REPORT_PROMPT, parse_mode="HTML")
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_hacks")
def handle_menu_hacks(call):
    markup = InlineKeyboardMarkup()
    for name, url in HACKS_LINKS:
        markup.add(InlineKeyboardButton(name, url=url))
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        "🎮 <b>هاكات روبلوكس</b>\n\nاختر أحد التطبيقات للتحميل:",
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_bypass")
def handle_menu_bypass(call):
    uid = call.from_user.id if call.from_user else call.message.chat.id
    bypass_mode.add(uid)
    search_mode.discard(uid)
    report_mode.discard(uid)
    bot.send_message(
        call.message.chat.id,
        "🔓 <b>تجاوز مفتاح دلتا</b>\n\n"
        "أرسل الآن رابط المفتاح الذي ظهر لك في Delta:",
        parse_mode="HTML",
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_scripts")
def handle_menu_scripts(call):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        *[
            InlineKeyboardButton(label, callback_data=f"useful_{key}")
            for key, label, _ in USEFUL_SCRIPTS
        ]
    )
    markup.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    bot.send_message(
        call.message.chat.id,
        "🛠 <b>السكربتات المفيدة</b>\n\nاختر السكربت:",
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("useful_"))
def handle_useful_script(call):
    key = (call.data or "").replace("useful_", "", 1)
    item = USEFUL_SCRIPTS_MAP.get(key)
    if not item:
        bot.answer_callback_query(call.id, "⚠️ السكربت غير متوفر.", show_alert=True)
        return

    label, code = item
    bot.send_message(
        call.message.chat.id,
        f"{html.escape(label)}\n\n"
        f'<pre><code class="language-lua">{html.escape(code)}</code></pre>',
        parse_mode="HTML",
        disable_web_page_preview=True,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


# ─────────────────────────────────────────────
# قائمة "📂 سكربتات" (قائمة + قوائم داخلية)
# ─────────────────────────────────────────────
def new_scripts_markup(items, back_data=None):
    markup = InlineKeyboardMarkup(row_width=1)
    for it in items:
        prefix = "nsf_" if "children" in it else "nss_"
        markup.add(InlineKeyboardButton(it["label"], callback_data=f"{prefix}{it['key']}"))
    if back_data:
        markup.add(InlineKeyboardButton("🔙 رجوع", callback_data=back_data))
    markup.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return markup


def build_new_script_text(item):
    parts = [f"<b>{html.escape(item['label'])}</b>"]
    if item.get("note"):
        parts.append(html.escape(item["note"]))
    features = item.get("features")
    if features:
        parts.append(
            "الميزات 👇\n"
            f"<blockquote>{html.escape(chr(10).join(features))}</blockquote>"
        )
        parts.append("اضغط على سكربت للحصول عليه 👇")
    # علامة واحدة (inline code) = اضغط على السكربت لنسخه
    parts.append(f"<code>{html.escape(item['code'])}</code>")
    return "\n\n".join(parts)


def show_menu(call, text, markup):
    """يعدّل نفس الرسالة (قائمة داخل قائمة)، وإن تعذّر يرسل رسالة جديدة."""
    try:
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="HTML",
            reply_markup=markup,
        )
    except Exception:
        bot.send_message(
            call.message.chat.id, text, parse_mode="HTML", reply_markup=markup
        )


@bot.callback_query_handler(func=lambda call: call.data == "menu_nscripts")
def handle_menu_nscripts(call):
    bot.send_message(
        call.message.chat.id,
        "📂 <b>سكربتات</b>\n\nاختر السكربت:",
        parse_mode="HTML",
        reply_markup=new_scripts_markup(NEW_SCRIPTS_MENU),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "nsback")
def handle_nscripts_back(call):
    # الرجوع من قائمة داخلية إلى قائمة "سكربتات" الرئيسية (تعديل نفس الرسالة)
    show_menu(
        call,
        "📂 <b>سكربتات</b>\n\nاختر السكربت:",
        new_scripts_markup(NEW_SCRIPTS_MENU),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("nsf_"))
def handle_nscripts_folder(call):
    key = (call.data or "").replace("nsf_", "", 1)
    folder = NEW_FOLDERS_BY_KEY.get(key)
    if not folder:
        bot.answer_callback_query(call.id, "⚠️ القائمة غير متوفرة.", show_alert=True)
        return
    show_menu(
        call,
        f"<b>{html.escape(folder['label'])}</b>\n\nاختر السكربت:",
        new_scripts_markup(folder["children"], back_data="nsback"),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("nss_"))
def handle_nscripts_script(call):
    key = (call.data or "").replace("nss_", "", 1)
    item = NEW_SCRIPTS_BY_KEY.get(key)
    if not item:
        bot.answer_callback_query(call.id, "⚠️ السكربت غير متوفر.", show_alert=True)
        return

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        build_new_script_text(item),
        parse_mode="HTML",
        reply_markup=markup,
        disable_web_page_preview=True,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


def codes_menu_markup():
    markup = InlineKeyboardMarkup(row_width=1)
    for item in MAP_CODES:
        markup.add(InlineKeyboardButton(item["label"], callback_data=f"codes_{item['key']}"))
    markup.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return markup


def build_codes_text(item):
    # كل كود داخل <code> مستقل = ينسخ لحاله بالضغط عليه
    codes_block = "\n".join(f"<code>{html.escape(c)}</code>" for c in item["codes"])
    return f"{html.escape(item['title'])}\n\n{codes_block}\n\n{html.escape(item['footer'])}"


@bot.callback_query_handler(func=lambda call: call.data == "menu_codes")
def handle_menu_codes(call):
    bot.send_message(
        call.message.chat.id,
        "🗒️ <b>أكواد مابات</b>\n\nاختر الماب:",
        parse_mode="HTML",
        reply_markup=codes_menu_markup(),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("codes_"))
def handle_map_codes(call):
    key = (call.data or "").replace("codes_", "", 1)
    item = MAP_CODES_BY_KEY.get(key)
    if not item:
        bot.answer_callback_query(call.id, "⚠️ الأكواد غير متوفرة.", show_alert=True)
        return

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        build_codes_text(item),
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_main")
def handle_menu_main(call):
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    bot.send_message(
        call.message.chat.id,
        "القائمة الرئيسية 👇",
        reply_markup=main_menu_markup(),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_help")
def handle_menu_help(call):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton(SEARCH_BTN_TEXT, callback_data="menu_search"))
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        HELP_TEXT,
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("card_"))
def handle_card_callbacks(call):
    data = call.data or ""
    user_id = call.from_user.id if call.from_user else call.message.chat.id
    chat_id = call.message.chat.id

    if data.startswith("card_nav_"):
        try:
            target_idx = int(data.replace("card_nav_", "", 1))
            send_script_card(
                chat_id, user_id, target_idx, message_id=call.message.message_id
            )
        except ValueError:
            pass

    elif data.startswith("card_copy_"):
        key = data.replace("card_copy_", "", 1)
        payload = script_payload_cache.get(key)
        if not payload:
            bot.answer_callback_query(
                call.id, "⚠️ انتهت صلاحية السكربت، ابحث مجدداً.", show_alert=True
            )
            return

        raw_code = payload["script"]
        title = payload["title"]
        formatted_code = f'<pre><code class="language-lua">{html.escape(raw_code)}</code></pre>'

        if len(formatted_code) > 4000:
            file_path = f"copy_{user_id}.txt"
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(raw_code)
                with open(file_path, "rb") as f:
                    bot.send_document(chat_id, f, caption=f"📜 {title[:120]}")
            finally:
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass
        else:
            bot.send_message(chat_id, formatted_code, parse_mode="HTML")

    elif data == "card_close":
        try:
            bot.delete_message(chat_id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            chat_id, "اضغط على الزر لبحث جديد 👇", reply_markup=main_menu_markup()
        )

    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


def setup_commands():
    """يسجّل قائمة الأوامر (زر القائمة) عند تيليجرام."""
    try:
        bot.set_my_commands([BotCommand("start", "اعاده تشغيل البوت")])
        bot.set_chat_menu_button(menu_button=MenuButtonCommands(type="commands"))
    except Exception as e:
        print(f"تعذر ضبط قائمة الأوامر: {e}")


if __name__ == "__main__":
    setup_commands()
    notify_startup()
    bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
import html
import json
import os
import re
import threading
import telebot
from telebot.types import (
    BotCommand,
    InlineKeyboardMarkup as _BaseInlineKeyboardMarkup,
    InlineKeyboardButton,
    MenuButtonCommands,
)
import cloudscraper


class InlineKeyboardMarkup(_BaseInlineKeyboardMarkup):
    """لوحة أزرار تلوّن الصفوف تلقائياً (success = أخضر ، danger = أحمر):
    - القوائم العادية: صف أخضر ثم صف أحمر بالتناوب.
    - القائمة الرئيسية فقط (by_size=True): الزر الكبير أحمر واللي جنب بعض أخضر."""

    ROW_STYLES = ("success", "danger")
    by_size = False

    def to_dict(self):
        data = super().to_dict()
        for i, row in enumerate(data.get("inline_keyboard", [])):
            if self.by_size:
                style = "danger" if len(row) == 1 else "success"
            else:
                style = self.ROW_STYLES[i % len(self.ROW_STYLES)]
            for button in row:
                button["style"] = style
        return data

# ضع التوكن في متغير بيئة BOT_TOKEN (لا تكتبه داخل الكود)
TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT_ID = 8507769505

SEARCH_BTN_TEXT = "🔍 البحث بالذكاء الاصطناعي"
HELP_BTN_TEXT = "ℹ️ شرح بوت"
REPORT_BTN_TEXT = "📩 إرسال بلاغ"
HACKS_BTN_TEXT = "🎮 هاكات روبلوكس"
SCRIPTS_BTN_TEXT = "🛠 سكربتات مفيدة"
NSCRIPTS_BTN_TEXT = "📂 سكربتات"
CODES_BTN_TEXT = "🗒️ أكواد مابات"
BYPASS_BTN_TEXT = "🔓 تجاوز مفتاح دلتا"

# إعدادات خدمة التجاوز
BYPASS_SITE = "https://x1ink.xyz/"
# عنوان الطلب الفعلي الذي يرسله الموقع عند الضغط على "تجاوز"
# (يظهر في المتصفح: F12 ← Network). اتركه فارغاً = الزر غير مفعّل بعد.
BYPASS_API_URL = ""
# اسم الحقل الذي يحمل الرابط في ذلك الطلب
BYPASS_API_FIELD = "url"

# السكربتات المفيدة: (المفتاح، نص الزر، محتوى السكربت)
# الترتيب هنا هو نفس ترتيب الأزرار في القائمة (زرّان في كل صف)
USEFUL_SCRIPTS = [
    ("fly", "✈️ طيران",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/MrLamon/MLamon-Hub/refs/heads/main/Protected_8230641029096510.txt"))()'),
    ("emotes", "💃 رقصات",
     'loadstring(game:HttpGet("https://rawscripts.net/raw/Universal-Script-Free-All-Emotes-102066"))()'),
    ("aimbot", "🎯 إيم بوت",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/HomeMadeScripts/Camlock-aimlock/main/obf_Wxr6QgzF76G1y2Ch77KN4Zt5Nz0A6GIl61gitv3mRR2t3V103al5d0g26s4KY04r.lua.txt"))()'),
    ("esp", "🔍 كشف اللاعب",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/PETRy-com44/esp/refs/heads/main/obfuscated_script-1770935415752.lua.txt"))()'),
    ("autoclick", "🖱 أوتو كليكر",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/as6cd0/SP_Hub/refs/heads/main/AutoClicker"))()'),
    ("speed", "⚡ سرعة",
     'loadstring(game:HttpGet("https://pastebin.com/raw/0m52kRnj"))()'),
    ("nav", "🚶 التنقّل",
     "loadstring(game:HttpGet('https://raw.githubusercontent.com/Ndora1/Ndora1/main/Nokies'))()"),
    ("lock", "🔒 القفل",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/Sector9922/SECTOR-SHIFT-LOCK/main/SECTOR%20SHIFT%20LOCK"))()'),
    ("grief", "💥 التخريب",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/VR7ss/OMK/refs/heads/main/VR7-ON-TOP"))()'),
    ("gravity", "🌌 الجاذبية",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/MrLamon/MLamon-Hub/refs/heads/main/Gravity-MLamon-Hub.txt"))()'),
]
USEFUL_SCRIPTS_MAP = {key: (label, code) for key, label, code in USEFUL_SCRIPTS}

# ─────────────────────────────────────────────
# قائمة "📂 سكربتات" (الجديدة)
# كل عنصر إما سكربت (code) أو قائمة داخلية (children)
# حقول اختيارية: note (سطر تحت الاسم) ، features (ميزات تظهر كاقتباس)
# ─────────────────────────────────────────────
NEW_SCRIPTS_MENU = [
    {
        "key": "dhaban",
        "label": "صيد الضبان🦎",
        "code": 'loadstring(game:HttpGet("https://flowauth.net/v1/loaders/6e81bb069d9f81d19b73522a5d72c007.lua"))()',
    },
    {
        "key": "bloxfruit",
        "label": "بلوكس فروت | BloxFruit 🔥",
        "children": [
            {
                "key": "bf_gravity",
                "label": "سكربت : جرافيتي 🔥",
                "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/Dev-GravityHub/BloxFruit/refs/heads/main/Main.lua"))()',
            },
            {
                "key": "bf_quantum",
                "label": "سكربت : كوانتنامو 🔥",
                "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/flazhy/QuantumOnyx/refs/heads/main/QuantumOnyx.lua"))()',
            },
            {
                "key": "bf_hoho",
                "label": "سكربت : هوهو 🔥",
                "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/acsu123/HOHO_H/main/Loading_UI"))()',
            },
        ],
    },
    {
        "key": "dandy",
        "label": "سكربت: داندي وورلد 🔥",
        "note": "🔑 بدون مفتاح ❌",
        "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/Team-Noxious/Roblox/refs/heads/main/Loader.lua"))({load = "BSGUI", fix = false})',
    },
    {
        "key": "mvs",
        "label": "سكربت: Murderers VS Sheriffs قوي 💪",
        "note": "🔑 دون مفتاح ❌",
        "code": 'loadstring(game:HttpGet("https://scriptblox.com/raw/MVSD-or-Murderers-VS-Sheriffs-Duels-Mono-hub-231267"))()',
    },
    {
        "key": "brookhaven",
        "label": "سكربت: Brookhaven",
        "note": "🔑 دون مفتاح ❌",
        "code": 'loadstring(game:HttpGet("https://pastefy.app/4ijbVM3c/raw", true))()',
    },
    {
        "key": "kinglegacy",
        "label": "سكربت: King Legacy",
        "note": "🔑 دون مفتاح ❌",
        "features": [
            "· فارم المستوى تلقائيًا",
            "· فارم المواد تلقائيًا",
            "· فارم الحلويات تلقائيًا",
            "· فارم الزعماء تلقائيًا",
            "· أحداث تلقائية",
            "· استخدام المهارات تلقائيًا",
            "· إحصائيات تلقائية",
            "· قتل اللاعبين تلقائيًا",
            "· شراء الفواكه تلقائيًا",
            "· شراء المفاتيح تلقائيًا",
            "· انتقالات آنية",
            "· إي إس بي [اللاعبين، فاكهة الشيطان، سفينة الأشباح والجزيرة]",
        ],
        "code": 'loadstring(game:HttpGet("http://luminon.top/loader.lua"))()',
    },
]

# خرائط للبحث السريع: مفتاح السكربت ← العنصر ، ومفتاح القائمة ← (العنصر)
NEW_SCRIPTS_BY_KEY = {}
NEW_FOLDERS_BY_KEY = {}
for _item in NEW_SCRIPTS_MENU:
    if "children" in _item:
        NEW_FOLDERS_BY_KEY[_item["key"]] = _item
        for _child in _item["children"]:
            NEW_SCRIPTS_BY_KEY[_child["key"]] = _child
    else:
        NEW_SCRIPTS_BY_KEY[_item["key"]] = _item

# ─────────────────────────────────────────────
# قائمة "🗒️ أكواد مابات": كل عنصر = (المفتاح، نص الزر، العنوان، الأكواد، سطر الختام)
# كل كود يظهر لحاله، وبالضغط عليه في تيليجرام ينسخ مباشرة
# ─────────────────────────────────────────────
MAP_CODES = [
    {
        "key": "bf",
        "label": "Blox Fruit | بلوكس فروت  🔥",
        "title": "أكواد بلوكس فروت :-)",
        "codes": [
            "1LOSTADMIN",
            "ADMINFIGHT",
            "GIFTING_HOURS",
            "Sub2Fer999",
            "Enyu_is_Pro",
            "JCWK",
            "MagicBUS",
            "KittGaming",
            "Sub2CaptainMaui",
            "ADMIN_STRENGTH",
            "DRAGONABUSE",
            "NOOB2PRO",
            "DEVSCOOKING",
        ],
        "footer": "اي كود تضغط عليه ينسخ مباشرةً ❕",
    },
    {
        "key": "dandy",
        "label": "داندي وورلد | dandy World 🔥",
        "title": "أكواد داندي وورلد :-)",
        "codes": ["ACHOR"],
        "footer": "أي كود تضغط عليه ينسخ مباشرةً❕",
    },
    {
        "key": "n99",
        "label": "99 ليلة في الغابة 🔥",
        "title": "كل الاكواد شغاله 🌞",
        "codes": ["awardwinner_yay", "forestwakesup26"],
        "footer": "أي كود تكبس عليه ينتسخ عندك فورا ❕",
    },
]
MAP_CODES_BY_KEY = {item["key"]: item for item in MAP_CODES}

HACKS_LINKS = [
    ("Delta Executor", "https://delta-executor.com/download/"),
    ("Codex Executor", "https://codexexecutor.net/android/"),
    ("Arceus X", "https://arceusx.com/"),
]

REPORT_PROMPT = (
    "📩 <b>إرسال بلاغ</b>\n\n"
    "اكتب البلاغ الذي تريد إرساله للإدارة:"
)

HELP_TEXT = (
    "ℹ️ <b>شرح بوت هاكات و سكربتات PX</b>\n\n"
    "🎮 <b>مرحباً بك في بوت PX!</b>\n"
    "بوت يساعدك في البحث عن صفحات السكربتات والاطلاع على معلوماتها.\n\n"
    "🔎 <b>البحث:</b>\n"
    "اضغط البحث بالذكاء الاصطناعي، ثم اكتب اسم اللعبة أو الماب.\n\n"
    "📄 <b>النتائج:</b>\n"
    "ستظهر النتائج على شكل أزرار. اختر أي نتيجة لعرض صورتها ومعلوماتها.\n\n"
    "🏅 <b>تقييم المجتمع:</b>\n"
    "يمكنك مشاهدة الإعجابات وعدم الإعجاب ومؤشرات تقييم المستخدمين إذا توفرت.\n\n"
    "⭐ <b>التقييمات:</b>\n"
    "يمكنك تقييم البوت من نجمة إلى خمس نجوم.\n\n"
    "⚠️ <b>تنبيه:</b>\n"
    "تقييمات المجتمع لا تضمن سلامة السكربتات أو موثوقيتها التقنية.\n\n"
    "━━━━━━━━━━━━━━\n"
    "📞 الدعم: @DX_QI\n"
    "بوت هاكات و سكربتات PX"
)

bot = telebot.TeleBot(TOKEN)
bot.remove_webhook()


# حذف تلقائي لكل رسائل البوت (نصوص، صور، ملفات، وردود reply) بعد 20 دقيقة
# بشرط تكون مرسلة في قروب/سوبر قروب. في الخاص ما تنحذف أي رسالة.
def _auto_delete_in_groups(original):
    def wrapper(*args, **kwargs):
        sent = original(*args, **kwargs)
        try:
            chat = getattr(sent, "chat", None)
            if chat is not None and chat.type in ("group", "supergroup"):
                schedule_delete(chat.id, sent.message_id)
        except Exception:
            pass
        return sent

    return wrapper


for _method_name in ("send_message", "send_photo", "send_document"):
    setattr(bot, _method_name, _auto_delete_in_groups(getattr(bot, _method_name)))

scraper = cloudscraper.create_scraper(
    browser={"browser": "chrome", "platform": "windows", "desktop": True}
)

user_results = {}
script_payload_cache = {}
report_mode = set()  # المستخدمون الذين ضغطوا زر البلاغ وينتظرون كتابة البلاغ
bypass_mode = set()  # المستخدمون الذين ضغطوا زر تجاوز مفتاح دلتا وينتظرون إرسال الرابط


# ─────────────────────────────────────────────
# إشعار المستخدم الجديد: يصلك إشعار مرة واحدة فقط عند أول استخدام للبوت
# (يُحفظ الآيديات في ملف users.json بجانب الكود)
# ─────────────────────────────────────────────
USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")
_users_lock = threading.Lock()


def _load_known_users():
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return set(int(x) for x in json.load(f))
    except Exception:
        return set()


known_users = _load_known_users()


def _save_known_users():
    try:
        tmp_path = USERS_FILE + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(sorted(known_users), f)
        os.replace(tmp_path, USERS_FILE)
    except Exception as e:
        print(f"تعذر حفظ قائمة المستخدمين: {e}")


def notify_new_user(user):
    """إذا كان المستخدم جديداً: يسجّله ويرسل لك إشعاراً (الآيدي + الاسم + اليوزر)."""
    if not user or getattr(user, "is_bot", False):
        return
    uid = user.id
    if uid == CHAT_ID:
        return

    with _users_lock:
        if uid in known_users:
            return
        known_users.add(uid)
        _save_known_users()

    full_name = html.escape(
        " ".join(filter(None, [user.first_name, getattr(user, "last_name", None)]))
        or "غير معروف"
    )
    username = f"@{html.escape(user.username)}" if user.username else "لا يوجد"

    text = (
        "🆕 <b>مستخدم جديد دخل البوت</b>\n\n"
        f"🆔 <b>الآيدي:</b> <code>{uid}</code>\n"
        f"👤 <b>اسم الحساب:</b> {full_name}\n"
        f"🔗 <b>اليوزر:</b> {username}\n"
        f"👥 <b>عدد المستخدمين:</b> {len(known_users)}"
    )

    def _send():
        try:
            bot.send_message(CHAT_ID, text, parse_mode="HTML")
        except Exception:
            pass

    # نرسل الإشعار في خيط منفصل حتى لا يؤخر رد البوت على المستخدم
    threading.Thread(target=_send, daemon=True).start()


# نلتقط كل تحديث (رسالة أو ضغطة زر) قبل معالجته، فيشمل أي طريقة يستخدم بها المستخدم البوت
_original_process_new_updates = bot.process_new_updates


def _process_new_updates_with_tracking(updates):
    for update in updates:
        try:
            if getattr(update, "message", None):
                notify_new_user(update.message.from_user)
            elif getattr(update, "callback_query", None):
                notify_new_user(update.callback_query.from_user)
        except Exception:
            pass
    _original_process_new_updates(updates)


bot.process_new_updates = _process_new_updates_with_tracking


def main_menu_markup():
    # الترتيب (من اليمين لليسار في واجهة عربية):
    # صف 1: سكربتات | هاكات   صف 2: البحث   صف 3: الشرح | سكربتات مفيدة   صف 4: البلاغ
    markup = InlineKeyboardMarkup()
    markup.by_size = True  # القائمة الرئيسية فقط: الكبير أحمر واللي جنب بعض أخضر
    markup.row(
        InlineKeyboardButton(NSCRIPTS_BTN_TEXT, callback_data="menu_nscripts"),
        InlineKeyboardButton(HACKS_BTN_TEXT, callback_data="menu_hacks"),
    )
    markup.row(InlineKeyboardButton(SEARCH_BTN_TEXT, callback_data="menu_search"))
    markup.row(InlineKeyboardButton(CODES_BTN_TEXT, callback_data="menu_codes"))
    markup.row(
        InlineKeyboardButton(HELP_BTN_TEXT, callback_data="menu_help"),
        InlineKeyboardButton(SCRIPTS_BTN_TEXT, callback_data="menu_scripts"),
    )
    markup.row(InlineKeyboardButton(REPORT_BTN_TEXT, callback_data="menu_report"))
    return markup


def notify_startup():
    if not CHAT_ID:
        return
    try:
        bot.send_message(
            CHAT_ID,
            "✅ <b>تم تشغيل البوت بنجاح على السيرفر!</b>",
            parse_mode="HTML",
        )
    except Exception:
        pass


def build_image_url(item):
    game_obj = item.get("game") if isinstance(item.get("game"), dict) else {}
    raw_img = str(game_obj.get("imageUrl") or item.get("image") or "").strip()
    if raw_img.startswith("/"):
        return f"https://scriptblox.com{raw_img}"
    if raw_img.startswith("http://") or raw_img.startswith("https://"):
        return raw_img
    return ""


def forward_report(message):
    """يرسل البلاغ إلى CHAT_ID مع بيانات المرسل."""
    user = message.from_user
    uid = user.id if user else message.chat.id
    full_name = html.escape(
        " ".join(filter(None, [getattr(user, "first_name", None), getattr(user, "last_name", None)]))
        or "غير معروف"
    )
    username = f"@{user.username}" if user and user.username else "لا يوجد"

    header = (
        "📩 <b>بلاغ جديد</b>\n\n"
        f"👤 <b>الاسم:</b> {full_name}\n"
        f"🔗 <b>اليوزر:</b> {html.escape(username)}\n"
        f"🆔 <b>الآيدي:</b> <code>{uid}</code>"
    )

    try:
        if message.content_type == "text":
            body = html.escape((message.text or "")[:3000])
            bot.send_message(
                CHAT_ID,
                f"{header}\n\n📝 <b>البلاغ:</b>\n{body}",
                parse_mode="HTML",
            )
        else:
            bot.send_message(CHAT_ID, header, parse_mode="HTML")
            bot.copy_message(CHAT_ID, message.chat.id, message.message_id)
        report_mode.discard(uid)
        bot.reply_to(
            message,
            "✅ تم إرسال بلاغك للإدارة، شكراً لك.",
            reply_markup=main_menu_markup(),
        )
    except Exception:
        bot.reply_to(message, "⚠️ تعذر إرسال البلاغ، حاول مرة أخرى لاحقاً.")


SEARCH_TTL_SECONDS = 20 * 60  # أي رسالة يرسلها البوت في القروب تختفي لحالها بعد 20 دقيقة


def schedule_delete(chat_id, message_id, delay=SEARCH_TTL_SECONDS):
    """يحذف الرسالة تلقائياً بعد المدة المحددة (لا يسبب خطأ إذا انحذفت قبلها)."""

    def _delete():
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass

    timer = threading.Timer(delay, _delete)
    timer.daemon = True
    timer.start()


def send_script_card(chat_id, user_id, index, message_id=None):
    scripts = user_results.get(user_id, [])
    if not scripts or index < 0 or index >= len(scripts):
        return

    item = scripts[index] if isinstance(scripts[index], dict) else {}
    title = html.escape(str(item.get("title") or "بدون عنوان"))
    game_obj = item.get("game") if isinstance(item.get("game"), dict) else {}
    game_name = html.escape(str(game_obj.get("name") or "عام"))
    has_key = "نعم 🔑" if item.get("key") else "لا 🔓"
    verified = "نعم ✅" if item.get("verified") else "لا ❌"
    views = item.get("views", 0)
    created_at = html.escape(str(item.get("createdAt") or "")[:10])
    raw_code = str(item.get("script") or "لا يوجد كود متاح")

    payload_key = f"{user_id}_{index}"
    script_payload_cache[payload_key] = {
        "title": str(item.get("title") or "script"),
        "script": raw_code,
    }

    short_code = (
        raw_code
        if len(raw_code) <= 1800
        else raw_code[:1800] + "\n-- ... (باقي السكربت في زر نسخ السكربت)"
    )
    escaped_code = html.escape(short_code)

    card_text = (
        f"🔹 <b>العنوان:</b> {title}\n"
        f"🎮 <b>الماب:</b> {game_name}\n"
        f"🔐 <b>نظام مفاتيح:</b> {has_key}\n"
        f"✅ <b>تم التحقق:</b> {verified}\n"
        f"👁 <b>مشاهدات:</b> {views}\n"
        f"🕒 <b>تاريخ النشر:</b> {created_at}\n"
        f"📄 <b>النتيجة:</b> {index + 1} من {len(scripts)}\n\n"
        f"📜 <b>السكربت:</b>\n"
        f'<pre><code class="language-lua">{escaped_code}</code></pre>'
    )

    image_url = build_image_url(item)

    markup = InlineKeyboardMarkup(row_width=2)
    nav_row = []
    if index > 0:
        nav_row.append(
            InlineKeyboardButton("➡️ رجوع", callback_data=f"card_nav_{index - 1}")
        )
    if index < len(scripts) - 1:
        nav_row.append(
            InlineKeyboardButton("⬅️ التالي", callback_data=f"card_nav_{index + 1}")
        )
    if nav_row:
        markup.add(*nav_row)

    markup.add(
        InlineKeyboardButton("📋 نسخ السكربت", callback_data=f"card_copy_{payload_key}")
    )
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))

    if message_id:
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass

    if image_url:
        try:
            bot.send_photo(
                chat_id,
                image_url,
                caption=card_text[:1024],
                reply_markup=markup,
                parse_mode="HTML",
            )
            return
        except Exception:
            pass

    bot.send_message(
        chat_id,
        card_text,
        reply_markup=markup,
        parse_mode="HTML",
        disable_web_page_preview=True,
    )


def bypass_link(link):
    """يرسل الرابط لموقع التجاوز ويرجع النتيجة كنص."""
    if not BYPASS_API_URL:
        raise RuntimeError("not_configured")

    response = scraper.post(
        BYPASS_API_URL,
        data={BYPASS_API_FIELD: link},
        headers={"Accept": "application/json", "Referer": BYPASS_SITE},
        timeout=45,
    )
    response.raise_for_status()

    candidate = ""
    try:
        data = response.json()
    except ValueError:
        data = None

    if isinstance(data, dict):
        for field in ("result", "bypassed", "key", "url", "link", "destination"):
            value = data.get(field)
            if isinstance(value, str) and value.strip():
                candidate = value.strip()
                break
    elif data is None:
        candidate = response.text.strip()

    if not candidate:
        raise RuntimeError("empty_result")
    return candidate[:1000]


def handle_bypass_request(message, uid):
    # نبحث عن أول رابط في الرسالة (الروابط الطويلة مقبولة حتى 4000 حرف)
    match = re.search(r"https?://\S{4,}", message.text or "")
    if not match or len(match.group(0)) > 4000:
        bot.reply_to(message, "⚠️ أرسل رابطاً صحيحاً يبدأ بـ https://")
        return
    link = match.group(0)

    bypass_mode.discard(uid)
    wait_msg = bot.reply_to(message, "⏳ جاري تجاوز الرابط، انتظر قليلاً...")

    try:
        result = bypass_link(link)
        text = f"✅ <b>تم التجاوز</b>\n\n<code>{html.escape(result)}</code>"
    except RuntimeError as e:
        if str(e) == "not_configured":
            text = "⚠️ هذه الخدمة غير مفعّلة حالياً."
        else:
            text = "❌ لم يرجع الموقع نتيجة، تأكد من الرابط وحاول لاحقاً."
    except Exception:
        text = "❌ تعذر الاتصال بالموقع، حاول لاحقاً."

    bot.edit_message_text(
        text,
        chat_id=message.chat.id,
        message_id=wait_msg.message_id,
        parse_mode="HTML",
        reply_markup=main_menu_markup(),
    )


@bot.message_handler(commands=["start"])
def send_welcome(message):
    uid = message.from_user.id if message.from_user else message.chat.id
    report_mode.discard(uid)
    bypass_mode.discard(uid)

    user = message.from_user
    name = html.escape(user.first_name) if user and user.first_name else "عزيزي المستخدم"

    welcome_text = (
        f"🎮 <b>مرحباً بك {name}</b>\n\n\n"
        "من خلال هذا البوت يمكنك الوصول إلى:\n\n"
        "➤ سكربتات وأدوات للمابات\n"
        "➤ البحث عن السكربتات بسهولة\n"
        "➤ أدوات وأوامر مفيدة\n"
        "➤ أقسام متنوعة وسهلة الاستخدام\n\n"
        "شكراً لك على استخدام البوت.\n\n"
        "━━━━━━━━━━━━━━\n"
        "📌 سبحان الله والحمد لله\n"
        "📞 الدعم: @DX_QI"
    )

    bot.send_message(
        message.chat.id,
        welcome_text,
        parse_mode="HTML",
        reply_markup=main_menu_markup(),
    )


@bot.message_handler(func=lambda message: True)
def search_scriptblox(message):
    uid = message.from_user.id if message.from_user else message.chat.id
    query = (message.text or "").strip()
    if not query or query.startswith("/"):
        return

    # وضع تجاوز مفتاح دلتا: الرسالة المتوقعة هي الرابط
    if uid in bypass_mode:
        handle_bypass_request(message, uid)
        return

    # وضع البلاغ: أي رسالة يرسلها المستخدم تذهب للإدارة
    if uid in report_mode:
        forward_report(message)
        return

    # كلمة "سكربتات" تفتح قائمة السكربتات مباشرة (نفس زر 📂 سكربتات)
    if query == "سكربتات":
        bot.send_message(
            message.chat.id,
            "📂 <b>سكربتات</b>\n\nاختر السكربت:",
            parse_mode="HTML",
            reply_markup=new_scripts_markup(NEW_SCRIPTS_MENU),
        )
        return

    # البحث: لازم تكتب "بحث" واسم الماب في نفس الرسالة (مثال: بحث Blox Fruits)
    # ما في أي وضع انتظار يبقى شغّال، فأي رسالة ثانية بعدها لا تُفسَّر كبحث
    quick = re.match(r"^\s*بحث(?:\s+(.+))?$", query, re.S)
    if quick:
        quick_query = (quick.group(1) or "").strip()
        if not quick_query:
            bot.reply_to(
                message,
                "✍️ اكتب كلمة «بحث» واسم الماب في نفس الرسالة، مثال:\nبحث Blox Fruits",
            )
            return
        run_scriptblox_search(message, uid, quick_query)
        return

    # أي رسالة ثانية غير "بحث <اسم>" أو "سكربتات": في القروب نتجاهلها بصمت،
    # وفي الخاص نذكّره بالصيغة الصحيحة (بدون تفعيل أي وضع انتظار)
    if message.chat.type in ("group", "supergroup"):
        return
    bot.send_message(
        message.chat.id,
        "✍️ اكتب «بحث» واسم الماب في نفس الرسالة، مثال:\nبحث Blox Fruits\n\n"
        "أو اختر من القائمة 👇",
        reply_markup=main_menu_markup(),
    )


def run_scriptblox_search(message, uid, query):
    wait_msg = bot.reply_to(message, "🔍 جاري البحث في ScriptBlox...")

    endpoints = [
        ("https://scriptblox.com/api/script/search", {"q": query, "max": 10}),
        ("https://scriptblox-api-proxy.vercel.app/api/search", {"q": query}),
    ]

    headers = {"Accept": "application/json"}
    data = None
    last_error = ""

    for url, params in endpoints:
        try:
            response = scraper.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()

            if response.text.strip().startswith("{"):
                data = response.json()
                break
            else:
                last_error = f"رد غير صالح من {url}"
        except Exception as e:
            last_error = str(e)
            continue

    if not isinstance(data, dict):
        bot.edit_message_text(
            f"⚠️ تعذر جلب البيانات.\nالسبب: <code>{html.escape(last_error[:300])}</code>",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            parse_mode="HTML",
            reply_markup=main_menu_markup(),
        )
        return

    result_obj = data.get("result") if isinstance(data.get("result"), dict) else {}
    scripts = (
        result_obj.get("scripts") if isinstance(result_obj.get("scripts"), list) else []
    )
    valid_scripts = [s for s in scripts if isinstance(s, dict)]

    if not valid_scripts:
        bot.edit_message_text(
            "❌ لم أجد أي سكربتات مطابقة لبحثك.",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            reply_markup=main_menu_markup(),
        )
        return

    user_results[uid] = valid_scripts
    try:
        bot.delete_message(message.chat.id, wait_msg.message_id)
    except Exception:
        pass

    send_script_card(message.chat.id, uid, 0)


@bot.message_handler(
    content_types=["photo", "video", "document", "voice", "audio", "video_note", "sticker"],
    func=lambda message: (message.from_user.id if message.from_user else message.chat.id)
    in report_mode,
)
def report_media(message):
    forward_report(message)


@bot.callback_query_handler(func=lambda call: call.data == "menu_search")
def handle_menu_search(call):
    report_mode.discard(call.from_user.id if call.from_user else call.message.chat.id)
    bypass_mode.discard(call.from_user.id if call.from_user else call.message.chat.id)
    bot.send_message(
        call.message.chat.id,
        "🔍 اكتب «بحث» واسم الماب في نفس الرسالة، مثال:\nبحث Blox Fruits",
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_report")
def handle_menu_report(call):
    uid = call.from_user.id if call.from_user else call.message.chat.id
    report_mode.add(uid)
    bypass_mode.discard(uid)
    bot.send_message(call.message.chat.id, REPORT_PROMPT, parse_mode="HTML")
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_hacks")
def handle_menu_hacks(call):
    markup = InlineKeyboardMarkup()
    for name, url in HACKS_LINKS:
        markup.add(InlineKeyboardButton(name, url=url))
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        "🎮 <b>هاكات روبلوكس</b>\n\nاختر أحد التطبيقات للتحميل:",
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_bypass")
def handle_menu_bypass(call):
    uid = call.from_user.id if call.from_user else call.message.chat.id
    bypass_mode.add(uid)
    report_mode.discard(uid)
    bot.send_message(
        call.message.chat.id,
        "🔓 <b>تجاوز مفتاح دلتا</b>\n\n"
        "أرسل الآن رابط المفتاح الذي ظهر لك في Delta:",
        parse_mode="HTML",
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_scripts")
def handle_menu_scripts(call):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        *[
            InlineKeyboardButton(label, callback_data=f"useful_{key}")
            for key, label, _ in USEFUL_SCRIPTS
        ]
    )
    markup.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    bot.send_message(
        call.message.chat.id,
        "🛠 <b>السكربتات المفيدة</b>\n\nاختر السكربت:",
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("useful_"))
def handle_useful_script(call):
    key = (call.data or "").replace("useful_", "", 1)
    item = USEFUL_SCRIPTS_MAP.get(key)
    if not item:
        bot.answer_callback_query(call.id, "⚠️ السكربت غير متوفر.", show_alert=True)
        return

    label, code = item
    bot.send_message(
        call.message.chat.id,
        f"{html.escape(label)}\n\n"
        f'<pre><code class="language-lua">{html.escape(code)}</code></pre>',
        parse_mode="HTML",
        disable_web_page_preview=True,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


# ─────────────────────────────────────────────
# قائمة "📂 سكربتات" (قائمة + قوائم داخلية)
# ─────────────────────────────────────────────
def new_scripts_markup(items, back_data=None):
    markup = InlineKeyboardMarkup(row_width=1)
    for it in items:
        prefix = "nsf_" if "children" in it else "nss_"
        markup.add(InlineKeyboardButton(it["label"], callback_data=f"{prefix}{it['key']}"))
    if back_data:
        markup.add(InlineKeyboardButton("🔙 رجوع", callback_data=back_data))
    markup.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return markup


def build_new_script_text(item):
    parts = [f"<b>{html.escape(item['label'])}</b>"]
    if item.get("note"):
        parts.append(html.escape(item["note"]))
    features = item.get("features")
    if features:
        parts.append(
            "الميزات 👇\n"
            f"<blockquote>{html.escape(chr(10).join(features))}</blockquote>"
        )
        parts.append("اضغط على سكربت للحصول عليه 👇")
    # علامة واحدة (inline code) = اضغط على السكربت لنسخه
    parts.append(f"<code>{html.escape(item['code'])}</code>")
    return "\n\n".join(parts)


def show_menu(call, text, markup):
    """يعدّل نفس الرسالة (قائمة داخل قائمة)، وإن تعذّر يرسل رسالة جديدة."""
    try:
        bot.edit_message_text(
            text,
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode="HTML",
            reply_markup=markup,
        )
    except Exception:
        bot.send_message(
            call.message.chat.id, text, parse_mode="HTML", reply_markup=markup
        )


@bot.callback_query_handler(func=lambda call: call.data == "menu_nscripts")
def handle_menu_nscripts(call):
    bot.send_message(
        call.message.chat.id,
        "📂 <b>سكربتات</b>\n\nاختر السكربت:",
        parse_mode="HTML",
        reply_markup=new_scripts_markup(NEW_SCRIPTS_MENU),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "nsback")
def handle_nscripts_back(call):
    # الرجوع من قائمة داخلية إلى قائمة "سكربتات" الرئيسية (تعديل نفس الرسالة)
    show_menu(
        call,
        "📂 <b>سكربتات</b>\n\nاختر السكربت:",
        new_scripts_markup(NEW_SCRIPTS_MENU),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("nsf_"))
def handle_nscripts_folder(call):
    key = (call.data or "").replace("nsf_", "", 1)
    folder = NEW_FOLDERS_BY_KEY.get(key)
    if not folder:
        bot.answer_callback_query(call.id, "⚠️ القائمة غير متوفرة.", show_alert=True)
        return
    show_menu(
        call,
        f"<b>{html.escape(folder['label'])}</b>\n\nاختر السكربت:",
        new_scripts_markup(folder["children"], back_data="nsback"),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("nss_"))
def handle_nscripts_script(call):
    key = (call.data or "").replace("nss_", "", 1)
    item = NEW_SCRIPTS_BY_KEY.get(key)
    if not item:
        bot.answer_callback_query(call.id, "⚠️ السكربت غير متوفر.", show_alert=True)
        return

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        build_new_script_text(item),
        parse_mode="HTML",
        reply_markup=markup,
        disable_web_page_preview=True,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


def codes_menu_markup():
    markup = InlineKeyboardMarkup(row_width=1)
    for item in MAP_CODES:
        markup.add(InlineKeyboardButton(item["label"], callback_data=f"codes_{item['key']}"))
    markup.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return markup


def build_codes_text(item):
    # كل كود داخل <code> مستقل = ينسخ لحاله بالضغط عليه
    codes_block = "\n".join(f"<code>{html.escape(c)}</code>" for c in item["codes"])
    return f"{html.escape(item['title'])}\n\n{codes_block}\n\n{html.escape(item['footer'])}"


@bot.callback_query_handler(func=lambda call: call.data == "menu_codes")
def handle_menu_codes(call):
    bot.send_message(
        call.message.chat.id,
        "🗒️ <b>أكواد مابات</b>\n\nاختر الماب:",
        parse_mode="HTML",
        reply_markup=codes_menu_markup(),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("codes_"))
def handle_map_codes(call):
    key = (call.data or "").replace("codes_", "", 1)
    item = MAP_CODES_BY_KEY.get(key)
    if not item:
        bot.answer_callback_query(call.id, "⚠️ الأكواد غير متوفرة.", show_alert=True)
        return

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        build_codes_text(item),
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_main")
def handle_menu_main(call):
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    bot.send_message(
        call.message.chat.id,
        "القائمة الرئيسية 👇",
        reply_markup=main_menu_markup(),
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == "menu_help")
def handle_menu_help(call):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton(SEARCH_BTN_TEXT, callback_data="menu_search"))
    markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="card_close"))
    bot.send_message(
        call.message.chat.id,
        HELP_TEXT,
        parse_mode="HTML",
        reply_markup=markup,
    )
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("card_"))
def handle_card_callbacks(call):
    data = call.data or ""
    user_id = call.from_user.id if call.from_user else call.message.chat.id
    chat_id = call.message.chat.id

    if data.startswith("card_nav_"):
        try:
            target_idx = int(data.replace("card_nav_", "", 1))
            send_script_card(
                chat_id, user_id, target_idx, message_id=call.message.message_id
            )
        except ValueError:
            pass

    elif data.startswith("card_copy_"):
        key = data.replace("card_copy_", "", 1)
        payload = script_payload_cache.get(key)
        if not payload:
            bot.answer_callback_query(
                call.id, "⚠️ انتهت صلاحية السكربت، ابحث مجدداً.", show_alert=True
            )
            return

        raw_code = payload["script"]
        title = payload["title"]
        formatted_code = f'<pre><code class="language-lua">{html.escape(raw_code)}</code></pre>'

        if len(formatted_code) > 4000:
            file_path = f"copy_{user_id}.txt"
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(raw_code)
                with open(file_path, "rb") as f:
                    bot.send_document(chat_id, f, caption=f"📜 {title[:120]}")
            finally:
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass
        else:
            bot.send_message(chat_id, formatted_code, parse_mode="HTML")

    elif data == "card_close":
        try:
            bot.delete_message(chat_id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            chat_id, "اضغط على الزر لبحث جديد 👇", reply_markup=main_menu_markup()
        )

    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


def setup_commands():
    """يسجّل قائمة الأوامر (زر القائمة) عند تيليجرام."""
    try:
        bot.set_my_commands([BotCommand("start", "اعاده تشغيل البوت")])
        bot.set_chat_menu_button(menu_button=MenuButtonCommands(type="commands"))
    except Exception as e:
        print(f"تعذر ضبط قائمة الأوامر: {e}")


if __name__ == "__main__":
    setup_commands()
    notify_startup()
    bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
