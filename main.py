# pip install python-telegram-bot==21.6
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM"
SUPPORT = "@DX_QI"  # يوزر الدعم

# ====== محتوى كل زر (فاضي - عبّيه براحتك) ======
PAGES = {
    "scripts": "",
    "roblox": "",
    "ai_search": "",
    "auto_post": "",
    "ratings": "",
    "useful": "",
    "help": "",
    "report": "",
}


def main_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("📜 السكربتات", callback_data="scripts"),
            InlineKeyboardButton("🎮 هاكات روبلوكس", callback_data="roblox"),
        ],
        [InlineKeyboardButton("🔎 البحث بالذكاء الاصطناعي", callback_data="ai_search")],
        [InlineKeyboardButton("📢 النشر التلقائي", callback_data="auto_post")],
        [
            InlineKeyboardButton("⭐ التقييمات", callback_data="ratings"),
            InlineKeyboardButton("🛠 سكربتات مفيدة", callback_data="useful"),
        ],
        [InlineKeyboardButton("ℹ️ شرح البوت", callback_data="help")],
        [InlineKeyboardButton("📩 إرسال بلاغ", callback_data="report")],
    ]
    return InlineKeyboardMarkup(keyboard)


def back_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("القائمة الرئيسية 🔙", callback_data="home")]]
    )


def welcome_text(user) -> str:
    username = f"@{user.username}" if user.username else "—"
    return (
        f"🎮 مرحباً بك {user.first_name}\n"
        f"👤 {username}\n\n"
        "من خلال هذا البوت يمكنك الوصول إلى:\n\n"
        "➤ سكربتات وأدوات للمابات\n"
        "➤ البحث عن السكربتات بسهولة\n"
        "➤ أدوات وأوامر مفيدة\n"
        "➤ أقسام متنوعة وسهلة الاستخدام\n\n"
        "شكراً لك على استخدام البوت.\n\n"
        "──────────────\n"
        "📌 سبحان الله والحمد لله\n"
        f"📞 الدعم: {SUPPORT}"
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        welcome_text(update.effective_user),
        reply_markup=main_menu(),
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "home":
        await query.edit_message_text(
            welcome_text(query.from_user),
            reply_markup=main_menu(),
        )
        return

    if data in PAGES:
        # لو المحتوى فاضي نعرض نص بسيط عشان تيليجرام ما يرفض رسالة فاضية
        text = PAGES[data] or "—"
        await query.edit_message_text(text, reply_markup=back_menu())


def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
