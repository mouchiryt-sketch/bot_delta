# إذا كتب المستخدم نصاً بدون أن يضغط على زر البحث أولاً
    if user_id not in waiting_for_search:
        bot.reply_to(
            message,
            "⚠️ للبحث عن سكربت، اضغط على زر <b>(🤖 البحث بالذكاء الاصطناعي)</b> أولاً:",
            reply_markup=main_menu(),
            parse_mode="HTML"
        )
        return

    # إزالة المستخدم من وضع الانتظار بعد إرسال الاسم (لأنه سيبدأ البحث الآن)
    waiting_for_search.discard(user_id)
    wait_msg = bot.reply_to(message, f"🤖 جاري البحث الذكي عن <b>{html.escape(query)}</b>...", parse_mode="HTML")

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

    markup = InlineKeyboardMarkup()
    for item in scripts:
        script_id = str(item.get("_id"))
        title = item.get("title", "بدون عنوان")
        game_name = item.get("game", {}).get("name", "عام")
        is_key = "🔑" if item.get("key") else "🆓"

        scripts_cache[script_id] = item
        btn_text = f"{is_key} {title} ({game_name})"
        markup.add(InlineKeyboardButton(text=btn_text[:60], callback_data=f"sb_{script_id}"))

    # زر للقيام ببحث جديد تحت النتائج
    markup.add(InlineKeyboardButton("🤖 بحث جديد بالذكاء الاصطناعي", callback_data="ai_search"))

    bot.edit_message_text(
        f"✅ إليك أفضل النتائج لـ <b>{html.escape(query)}</b>\n(🆓 بدون مفتاح | 🔑 يحتاج مفتاح):",
        chat_id=message.chat.id,
        message_id=wait_msg.message_id,
        reply_markup=markup,
        parse_mode="HTML"
    )

bot.infinity_polling()
