if data == "ai_search":
        waiting_for_search.add(user_id)
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_search"))
        
        try:
            bot.edit_message_text(
                "🤖 <b>تم تفعيل البحث الذكي!</b>\n\n✍️ أرسل لي الآن <b>اسم الماب أو اللعبة</b>:",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=markup,
                parse_mode="HTML"
            )
        except Exception:
            bot.send_message(
                call.message.chat.id,
                "🤖 <b>تم تفعيل البحث الذكي!</b>\n\n✍️ أرسل لي الآن <b>اسم الماب أو اللعبة</b>:",
                reply_markup=markup,
                parse_mode="HTML"
            )

    elif data == "cancel_search":
        waiting_for_search.discard(user_id)
        bot.edit_message_text(
            "👋 <b>أهلاً بك في البوت الذكي لسكربتات روبلوكس!</b>\n\nاضغط على الزر بالأسفل للبدء:",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=main_menu(),
            parse_mode="HTML"
        )

    elif data.startswith("nav_"):
        new_index = int(data.split('_')[1])
        send_script_card(call.message.chat.id, user_id, new_index, message_id=call.message.message_id)

    elif data == "close_card":
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass

    bot.answer_callback_query(call.id)

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    user_id = message.from_user.id
    query = message.text.strip()

    if query.startswith('/'):
        return

    if user_id not in waiting_for_search:
        bot.reply_to(
            message,
            "⚠️ للبحث عن سكربت، اضغط على زر <b>(🤖 البحث بالذكاء الاصطناعي)</b> أولاً:",
            reply_markup=main_menu(),
            parse_mode="HTML"
        )
        return

    waiting_for_search.discard(user_id)
    wait_msg = bot.reply_to(message, f"🤖 جاري البحث الذكي عن <b>{html.escape(query)}</b>...", parse_mode="HTML")

    # المسارات الصحيحة والكاملة للـ API
    endpoints = [
        ("https://scriptblox.com", {"q": query, "max": 10}),
        ("https://vercel.app", {"q": query})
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

    markup_back = InlineKeyboardMarkup()
    markup_back.add(InlineKeyboardButton("🤖 بحث جديد", callback_data="ai_search"))

    if not data:
        bot.edit_message_text(
            f"⚠️ تعذر جلب البيانات.\nالسبب: <code>{html.escape(last_error)}</code>",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            reply_markup=markup_back,
            parse_mode="HTML"
        )
        return

    scripts = data.get("result", {}).get("scripts", [])

    if not scripts:
        bot.edit_message_text(
            "❌ لم أجد أي سكربتات مطابقة لاسم هذا الماب.",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            reply_markup=markup_back
        )
        return

    user_search_results[user_id] = scripts
    try:
        bot.delete_message(message.chat.id, wait_msg.message_id)
    except Exception:
        pass
    send_script_card(message.chat.id, user_id, 0)

bot.infinity_polling()
