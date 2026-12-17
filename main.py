import os
import re
import sys
import time
import urllib.parse

import cloudscraper
import telebot
from telebot import types

# ====== الإعدادات ======
# ضع التوكن الجديد بين علامتي الاقتباس بالأسفل (بدون مسافات)
BOT_TOKEN = "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM"
# رقم الشات لإشعار التشغيل (اختياري، اتركه فارغاً "" لتعطيله)
CHAT_ID = "8507769505"

if BOT_TOKEN == "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM" or not BOT_TOKEN.strip():
    print("خطأ: عدّل سطر BOT_TOKEN في أعلى الملف وضع توكن البوت.")
    sys.exit(1)

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
scraper = cloudscraper.create_scraper(
    browser={"browser": "chrome", "platform": "windows", "mobile": False}
)

# حالة البحث ونتائج كل مستخدم
ai_search_users = set()
user_search_cache = {}


def safe_escape(text):
    if text is None or text == "":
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
        f"https://scriptblox.com/api/script/search?q={encoded_q}&page={page}",
        f"https://scriptblox.com/api/v1/script/search?q={encoded_q}&page={page}",
    ]

    for url in endpoints:
        try:
            resp = scraper.get(url, timeout=15)
            if resp.status_code != 200:
                print(f"[فشل] {url} -> {resp.status_code}: {resp.text[:150]}")
                continue

            data = resp.json()
            result_obj = data.get("result") or {}
            scripts = result_obj.get("scripts") or []
            total_pages = result_obj.get("totalPages") or 1

            if isinstance(scripts, list):
                return scripts, max(1, int(total_pages))
        except Exception as e:
            print(f"[خطأ] {url}: {e}")
            continue

    return [], 1


def extract_image_url(script):
    image = script.get("image")
    if image:
        image = str(image)
        return image if image.startswith("http") else f"https://scriptblox.com{image}"

    game = script.get("game")
    if isinstance(game, dict):
        game_img = game.get("imageUrl")
        if game_img:
            game_img = str(game_img)
            return game_img if game_img.startswith("http") else f"https://scriptblox.com{game_img}"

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

    game_obj = script.get("game")
    game_name_raw = None
    if isinstance(game_obj, dict):
        game_name_raw = game_obj.get("name")
    game_name = safe_escape(game_name_raw or script.get("gameName") or "غير محدد")

    has_key = "نعم 🔑" if script.get("key") else "لا / مجاني ✅"
    verified = "موثق ✔" if script.get("verified") else "غير موثق"
    created_at = safe_escape(script.get("createdAt") or script.get("date"))
    views_raw = script.get("views")
    views = safe_escape(views_raw if views_raw is not None else 0)

    caption = (
        f"📌 <b>السكربت:</b> {title}\n"
        f"🎮 <b>الماب:</b> {game_name}\n"
        f"🔐 <b>نظام مفاتيح:</b> {has_key}\n"
        f"🛡️ <b>الحالة:</b> {verified}\n"
        f"👁️ <b>المشاهدات:</b> {views}\n"
        f"🗓️ <b>تاريخ النشر:</b> {created_at}\n"
        f"━━━━━━━━━━━━━━\n"
        f"النتيجة <b>{index + 1}</b> من <b>{total}</b>"
    )
    # حد تليجرام لشرح الصورة 1024 حرف
    return caption[:1024]


def build_card_markup(user_id, index, total, page):
    markup = types.InlineKeyboardMarkup(row_width=2)

    nav_buttons = []
    if index > 0:
        nav_buttons.append(
            types.InlineKeyboardButton(
                "⬅️ السابق", callback_data=f"nav:{user_id}:{index - 1}:{page}"
            )
        )
    if index < total - 1:
        nav_buttons.append(
            types.InlineKeyboardButton(
                "التالي ➡️", callback_data=f"nav:{user_id}:{index + 1}:{page}"
            )
        )
    if nav_buttons:
        markup.row(*nav_buttons)

    markup.add(
        types.InlineKeyboardButton(
            "📋 نسخ السكربت", callback_data=f"copy:{user_id}:{index}:{page}"
        )
    )
    return markup


def send_script_card(chat_id, user_id, index=0, page=1, message_to_edit=None):
    cache = user_search_cache.get(user_id)
    if not cache:
        bot.send_message(chat_id, "انتهت جلسة البحث، أرسل /start للبحث من جديد.")
        return

    scripts = cache["scripts"]

    if not scripts:
        bot.send_message(chat_id, "لم يتم العثور على نتائج مطابقة.")
        return

    index = max(0, min(index, len(scripts) - 1))
    script = scripts[index]
    caption = build_card_caption(script, index, len(scripts))
    markup = build_card_markup(user_id, index, len(scripts), page)
    image_url = extract_image_url(script)

    if message_to_edit:
        try:
            bot.delete_message(chat_id, message_to_edit.message_id)
        except Exception as e:
            print(f"[تنبيه] تعذر حذف الرسالة: {e}")

    if image_url:
        try:
            bot.send_photo(chat_id, image_url, caption=caption, reply_markup=markup)
            return
        except Exception as e:
            print(f"[تنبيه] تعذر إرسال الصورة: {e}")

    bot.send_message(chat_id, caption, reply_markup=markup)


def smart_query_cleanup(text):
    text = text or ""
    cleaned = re.sub(r"[^\w\s\u0600-\u06FF-]", " ", text, flags=re.UNICODE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or text.strip()


def run_script_search(message, raw_query, page=1, smart_mode=False):
    user_id = message.from_user.id
    chat_id = message.chat.id
    query = smart_query_cleanup(raw_query) if smart_mode else raw_query.strip()

    status_msg = bot.send_message(
        chat_id, f"⏳ جاري البحث عن: <b>{safe_escape(query)}</b>..."
    )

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
    markup.add(
        types.InlineKeyboardButton(
            text="البحث بالذكاء الاصطناعي 🔎",
            callback_data="ai_search_start",
        )
    )

    bot.send_message(
        message.chat.id,
        "أهلاً بك! اضغط على الزر بالأسفل للبدء، أو اكتب اسم الماب مباشرة للبحث:",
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


@bot.callback_query_handler(func=lambda call: call.data.startswith(("nav:", "copy:")))
def handle_card_callbacks(call):
    try:
        parts = call.data.split(":")
        action = parts[0]
        target_user_id = int(parts[1])
        idx = int(parts[2])
        current_page = int(parts[3])
    except (ValueError, IndexError):
        bot.answer_callback_query(call.id, "بيانات غير صالحة.", show_alert=True)
        return

    if call.from_user.id != target_user_id:
        bot.answer_callback_query(
            call.id, "هذه البطاقة خاصة بمستخدم آخر.", show_alert=True
        )
        return

    cache = user_search_cache.get(target_user_id)
    if not cache:
        bot.answer_callback_query(call.id, "انتهت الجلسة، أرسل /start.", show_alert=True)
        return

    if action == "nav":
        bot.answer_callback_query(call.id)
        send_script_card(
            call.message.chat.id,
            target_user_id,
            index=idx,
            page=current_page,
            message_to_edit=call.message,
        )

    elif action == "copy":
        scripts = cache["scripts"]
        if 0 <= idx < len(scripts):
            code = extract_script_code(scripts[idx])
            bot.answer_callback_query(call.id)
            if code:
                bot.send_message(
                    call.message.chat.id,
                    f"📋 <b>كود السكربت:</b>\n<pre>{safe_escape(str(code)[:3900])}</pre>",
                )
            else:
                bot.send_message(
                    call.message.chat.id,
                    "كود السكربت غير متوفر مباشرة في هذه النتيجة.",
                )
        else:
            bot.answer_callback_query(call.id, "النتيجة غير موجودة.", show_alert=True)


@bot.message_handler(
    func=lambda message: bool(message.text) and not message.text.startswith("/")
)
def handle_text_message(message):
    user_id = message.from_user.id
    query = message.text.strip()

    if not query:
        return

    try:
        if user_id in ai_search_users:
            ai_search_users.discard(user_id)
            run_script_search(message, query, page=1, smart_mode=True)
        else:
            run_script_search(message, query, page=1, smart_mode=False)
    except Exception as e:
        print(f"[خطأ] أثناء البحث: {e}")
        bot.send_message(message.chat.id, "صار خطأ أثناء البحث، حاول مرة ثانية.")


def notify_startup():
    if not CHAT_ID:
        return
    try:
        bot.send_message(int(CHAT_ID), "✅ تم تشغيل البوت بنجاح وجاهز للعمل.")
    except Exception as e:
        print(f"[تنبيه] تعذر إرسال إشعار التشغيل: {e}")


if __name__ == "__main__":
    try:
        bot.remove_webhook()
    except Exception as e:
        print(f"[تنبيه] remove_webhook: {e}")

    notify_startup()
    print("البوت يعمل...")

    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            print(f"[خطأ] polling: {e}")
            time.sleep(5)
