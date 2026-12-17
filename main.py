
import os
import re
import time
import urllib.parse
import cloudscraper
import telebot
from telebot import types

# إعدادات البوت والإشعارات
BOT_TOKEN = os.getenv("9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM")
CHAT_ID = 8507769505

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
scraper = cloudscraper.create_scraper(
    browser={"browser": "chrome", "platform": "windows", "mobile": False}
)

# تخزين حالة البحث وحفظ نتائج البحث لكل مستخدم
ai_search_users = set()
user_search_cache = {}


def safe_escape(text):
    if not text:
        return "غير متوفر"
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def fetch_scriptblox_results(query, page=1):
    encoded_q = urllib.parse.quote(query.strip())
    endpoints = [
        f"https://scriptblox.com/api/v1/script/search?q={encoded_q}&page={page}",
        f"https://scriptblox.com/api/script/search?q={encoded_q}&page={page}",
    ]

    for url in endpoints:
        try:
            resp = scraper.get(url, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                result_obj = data.get("result", {})
                scripts = result_obj.get("scripts", [])
                total_pages = result_obj.get("totalPages", 1)
                if isinstance(scripts, list):
                    return scripts, max(1, int(total_pages or 1))
        except Exception:
            continue

    return [], 1


def extract_image_url(script):
    image = script.get("image")
    if image:
        if str(image).startswith("http"):
            return str(image)
        return f"https://scriptblox.com{image}"

    game = script.get("game") or {}
    game_img = game.get("imageUrl")
    if game_img:
        if str(game_img).startswith("http"):
            return str(game_img)
        return f"https://scriptblox.com{game_img}"

    return None


def extract_script_code(script):
    return (
        script.get("script")
        or script.get("code")
        or script.get("rawScript")
        or ""
    )


def build_card_caption(script, index, total):
    title = safe_escape(script.get("title") or "بدون عنوان")
    game_obj = script.get("game") or {}
    game_name = safe_escape(game_obj.get("name") or script.get("gameName") or "غير محدد")
    has_key = "نعم 🔑" if script.get("key") else "لا / مجاني ✅"
    verified = "موثق ✔" if script.get("verified") else "غير موثق"
    created_at = safe_escape(script.get("createdAt") or script.get("date") or "غير متوفر")
    views = safe_escape(script.get("views") if script.get("views") is not None else "0")
    slug = script.get("slug") or script.get("_id") or ""
    script_url = f"https://scriptblox.com/script/{slug}" if slug else "https://scriptblox.com"

    caption = (
        f"📌 <b>السكربت:</b> {title}\n"
        f"🎮 <b>الماب:</b> {game_name}\n"
        f"🔐 <b>نظام مفاتيح:</b> {has_key}\n"
        f"🛡️ <b>الحالة:</b> {verified}\n"
        f"👁️ <b>المشاهدات:</b> {views}\n"
        f"🗓️ <b>تاريخ النشر:</b> {created_at}\n"
        f"🔗 <b>الرابط:</b> {safe_escape(script_url)}\n"
        f"━━━━━━━━━━━━━━\n"
        f"النتيجة <b>{index + 1}</b> من <b>{total}</b>"
    )
    return caption


def build_card_markup(user_id, index, total, page, total_pages):
    markup = types.InlineKeyboardMarkup(row_width=2)

    nav_buttons = []
    if index > 0:
        nav_buttons.append(
            types.InlineKeyboardButton("⬅️ السابق", callback_data=f"nav:{user_id}:{index - 1}:{page}")
        )
    if index < total - 1:
        nav_buttons.append(
            types.InlineKeyboardButton("التالي ➡️", callback_data=f"nav:{user_id}:{index + 1}:{page}")
        )
    if nav_buttons:
        markup.row(*nav_buttons)

    page_buttons = []
    if page > 1:
        page_buttons.append(


types.InlineKeyboardButton(f"⏪ صفحة {page - 1}", callback_data=f"page:{user_id}:{page - 1}")
        )
    if page < total_pages:
        page_buttons.append(
            types.InlineKeyboardButton(f"صفحة {page + 1} ⏩", callback_data=f"page:{user_id}:{page + 1}")
        )
    if page_buttons:
        markup.row(*page_buttons)

    markup.add(
        types.InlineKeyboardButton("📋 نسخ السكربت", callback_data=f"copy:{user_id}:{index}:{page}")
    )
    return markup


def send_script_card(chat_id, user_id, index=0, page=1, message_to_edit=None):
    cache = user_search_cache.get(user_id)
    if not cache:
        bot.send_message(chat_id, "انتهت جلسة البحث، أرسل /start للبحث من جديد.")
        return

    scripts = cache["scripts"]
    total_pages = cache["total_pages"]

    if not scripts:
        bot.send_message(chat_id, "لم يتم العثور على نتائج مطابقة.")
        return

    index = max(0, min(index, len(scripts) - 1))
    script = scripts[index]
    caption = build_card_caption(script, index, len(scripts))
    markup = build_card_markup(user_id, index, len(scripts), page, total_pages)
    image_url = extract_image_url(script)

    if message_to_edit:
        try:
            bot.delete_message(chat_id, message_to_edit.message_id)
        except Exception:
            pass

    if image_url:
        try:
            bot.send_photo(chat_id, image_url, caption=caption, reply_markup=markup)
            return
        except Exception:
            pass

    bot.send_message(chat_id, caption, reply_markup=markup)


def smart_query_cleanup(text):
    cleaned = re.sub(r"[^\w\s\u0600-\u06FF-]", " ", text or "", flags=re.UNICODE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or text.strip()


def run_script_search(message, raw_query, page=1, smart_mode=False):
    user_id = message.from_user.id
    chat_id = message.chat.id
    query = smart_query_cleanup(raw_query) if smart_mode else raw_query.strip()

    status_msg = bot.send_message(chat_id, f"⏳ جاري البحث عن: <b>{safe_escape(query)}</b>...")

    scripts, total_pages = fetch_scriptblox_results(query, page=page)

    try:
        bot.delete_message(chat_id, status_msg.message_id)
    except Exception:
        pass

    if not scripts:
        bot.send_message(
            chat_id,
            "عذراً، ما لقيت سكربتات لهذا البحث. جرّب اسم ماب أو كلمة مفتاحية أوضح.",
        )
        return

    user_search_cache[user_id] = {
        "query": query,
        "scripts": scripts,
        "page": page,
        "total_pages": total_pages,
    }
    send_script_card(chat_id, user_id, index=0, page=page)


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_id = message.from_user.id
    ai_search_users.discard(user_id)

    markup = types.InlineKeyboardMarkup()
    btn_ai = types.InlineKeyboardButton(
        text="البحث بالذكاء الاصطناعي 🔎",
        callback_data="ai_search_start",
    )
    markup.add(btn_ai)

    bot.send_message(
        message.chat.id,
        "أهلاً بك! اضغط على الزر بالأسفل للبدء:",
        reply_markup=markup,
    )


@bot.callback_query_handler(func=lambda call: call.data == "ai_search_start")
def handle_ai_search_start(call):
    user_id = call.from_user.id
    ai_search_users.add(user_id)

    bot.answer_callback_query(call.id)
    bot.send_message(
        call.message.chat.id,
        "تم تفعيل البحث بالذكاء الاصطناعي 🔎\nاكتب الآن اسم الماب أو السكربت اللي تبحث عنه:",
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith(("nav:", "page:", "copy:")))
def handle_card_callbacks(call):
    parts = call.data.split(":")
    action = parts[0]
    target_user_id = int(parts[1])

    if call.from_user.id != target_user_id:
        bot.answer_callback_query(call.id, "هذه البطاقة خاصة بمستخدم آخر.", show_alert=True)
        return

    cache = user_search_cache.get(target_user_id)
    if not cache:
        bot.answer_callback_query(call.id, "انتهت الجلسة، أرسل /start.", show_alert=True)
        return

    if action == "nav":
        new_index = int(parts[2])
        current_page = int(parts[3])
        bot.answer_callback_query(call.id)
        send_script_card(
            call.message.chat.id,
            target_user_id,
            index=new_index,
            page=current_page,
            message_to_edit=call.message,
        )

    elif action == "page":
        new_page = int(parts[2])
        bot.answer_callback_query(call.id, f"جاري تحميل الصفحة {new_page}...")
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        run_script_search(call.message, cache["query"], page=new_page, smart_mode=False)

    elif action == "copy":
        idx = int(parts[2])
        scripts = cache["scripts"]
        if 0 <= idx < len(scripts):
            code = extract_script_code(scripts[idx])
            bot.answer_callback_query(call.id)
            if code:
                bot.send_message(
                    call.message.chat.id,
                    f"📋 <b>كود السكربت:</b>\n<pre>{safe_escape(code[:3900])}</pre>",
                )
            else:
                bot.send_message(
                    call.message.chat.id,
                    "كود السكربت غير متوفر مباشرة في هذه النتيجة، يمكنك فتح رابط السكربت من البطاقة.",
                )


@bot.message_handler(func=lambda message: message.text and not message.text.startswith("/"))
def handle_text_message(message):
    user_id = message.from_user.id
    query = message.text.strip()

    if not query:
        return

    if user_id in ai_search_users:
        ai_search_users.discard(user_id)
        run_script_search(message, query, page=1, smart_mode=True)
        return

    run_script_search(message, query, page=1, smart_mode=False)


def notify_startup():
    try:
        if CHAT_ID:
            bot.send_message(CHAT_ID, "✅ تم تشغيل البوت بنجاح وجاهز للعمل.")
    except Exception:
        pass


if __name__ == "__main__":
    try:
        bot.remove_webhook()
    except Exception:
        pass

    notify_startup()

    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception:
            time.sleep(5)
