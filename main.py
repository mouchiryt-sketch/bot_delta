
import html
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import cloudscraper

TOKEN = "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM"
bot = telebot.TeleBot(TOKEN)

scraper = cloudscraper.create_scraper(
    browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True}
)
scripts_cache = {}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "👋 أهلاً بك! أرسل اسم الماب أو السكربت (مثل Blox Fruits) وسأجلبه لك فوراً.")

@bot.message_handler(func=lambda message: True)
def search_scriptblox(message):
    query = message.text.strip()
    if query.startswith('/'):
        return

    wait_msg = bot.reply_to(message, "🔍 جاري البحث في ScriptBlox...")

    # المسارات الكاملة والصحيحة للـ API
    endpoints = [
        ("https://scriptblox.com/api/script/search", {"q": query, "max": 10}),
        ("https://scriptblox-api-proxy.vercel.app/api/search", {"q": query})
    ]

    headers = {
        "Accept": "application/json"
    }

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

    if not data:
        bot.edit_message_text(
            f"⚠️ تعذر جلب البيانات.\nالسبب: <code>{html.escape(last_error)}</code>",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            parse_mode="HTML"
        )
        return

    scripts = data.get("result", {}).get("scripts", [])

    if not scripts:
        bot.edit_message_text("❌ لم أجد أي سكربتات مطابقة لبحثك.", chat_id=message.chat.id, message_id=wait_msg.message_id)
        return

    markup = InlineKeyboardMarkup()
    
    for item in scripts:
        script_id = str(item.get("_id"))
        title = item.get("title", "بدون عنوان")
        game_name = item.get("game", {}).get("name", "عام")
        is_key = "🔑" if item.get("key") else "🆓"

        scripts_cache[script_id] = item

        btn_text = f"{is_key} {title} ({game_name})"
        markup.add(InlineKeyboardButton(text=btn_text[:60], callback_data=f"sb_{script_id}"))

    bot.edit_message_text(
        f"✅ إليك أفضل النتائج لـ <b>{html.escape(query)}</b>\n(🆓 بدون مفتاح | 🔑 يحتاج مفتاح):",
        chat_id=message.chat.id,
        message_id=wait_msg.message_id,
        reply_markup=markup,
        parse_mode="HTML"
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('sb_'))
def send_selected_script(call):
    script_id = call.data.split('_')[1]
    item = scripts_cache.get(script_id)

    if not item:
        bot.answer_callback_query(call.id, "⚠️ انتهت صلاحية البحث، ابحث مجدداً.", show_alert=True)
        return

    title = html.escape(item.get("title", "بدون عنوان"))
    game = html.escape(item.get("game", {}).get("name", "عام"))
    raw_code = item.get("script", "لا يوجد كود متاح")
    views = item.get("views", 0)

    text = (
        f"🎮 <b>اللعبة:</b> {game}\n"
        f"📜 <b>السكربت:</b> {title}\n"
        f"👁 <b>المشاهدات:</b> {views}\n\n"
        f"<pre><code class=\"language-lua\">{html.escape(raw_code)}</code></pre>"
    )

    if len(text) > 4000:
        with open("script.txt", "w", encoding="utf-8") as f:
            f.write(raw_code)
        with open("script.txt", "rb") as f:
            bot.send_document(call.message.chat.id, f, caption=f"📜 {item.get('title', 'script')}")
    else:
        bot.send_message(call.message.chat.id, text, parse_mode="HTML")

    bot.answer_callback_query(call.id)

bot.infinity_polling()

@bot.message_handler(func=lambda message: True)
def search_scriptblox(message):
    query = (message.text or "").strip()
    if not query or query.startswith("/"):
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
        )
        return

    user_results[message.from_user.id if message.from_user else message.chat.id] = valid_scripts
    try:
        bot.delete_message(message.chat.id, wait_msg.message_id)
    except Exception:
        pass

    send_script_card(
        message.chat.id,
        message.from_user.id if message.from_user else message.chat.id,
        0,
    )


@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("card_"))
def handle_card_callbacks(call):
    data = call.data or ""
    user_id = call.from_user.id if call.from_user else call.message.chat.id
    chat_id = call.message.chat.id

    if data.startswith("card_nav_"):
        try:
            target_idx = int(data.replace("card_nav_", "", 1))
            send_script_card(chat_id, user_id, target_idx, message_id=call.message.message_id)
        except ValueError:
            pass

    elif data.startswith("card_copy_"):
        key = data.replace("card_copy_", "", 1)
        payload = script_payload_cache.get(key)
        if not payload:
            bot.answer_callback_query(call.id, "⚠️ انتهت صلاحية السكربت، ابحث مجدداً.", show_alert=True)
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

    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass


if name == "main":
    notify_startup()
    bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
