import io
import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters,
)

BOT_TOKEN = "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM"
API_URL = "https://scriptblox.com/api/script/search"


async def search_scripts(name: str):
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(API_URL, params={"q": name, "max": 3})
        r.raise_for_status()
        return r.json().get("result", {}).get("scripts", [])[ 3:]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["waiting"] = True
    await update.message.reply_text("اعطني اسم الماب:")


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("waiting"):
        await update.message.reply_text("اكتب /start أول.")
        return

    context.user_data["waiting"] = False
    name = update.message.text.strip()

    try:
        scripts = await search_scripts(name)
    except Exception:
        await update.message.reply_text("صار خطأ في الاتصال بالموقع، جرب مرة ثانية.")
        return

    if not scripts:
        await update.message.reply_text("ما لقيت سكريبتات بهالاسم.")
        return

    context.user_data["scripts"] = scripts

    lines, buttons = [], []
    for i, s in enumerate(scripts):
        key_text = "🔑 بمفتاح" if s.get("key") else "✅ بدون مفتاح"
        lines.append(f"{i + 1}. {s.get('title', 'بدون اسم')}\n   {key_text}")
        buttons.append([InlineKeyboardButton(s.get("title", "بدون اسم")[:50],
                                             callback_data=f"s:{i}")])

    await update.message.reply_text(
        "\n\n".join(lines),
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    scripts = context.user_data.get("scripts")
    if not scripts:
        await query.message.reply_text("انتهت الجلسة، اكتب /start من جديد.")
        return

    s = scripts[int(query.data.split(":")[1])]
    code = s.get("script") or "السكريبت غير متوفر."
    key_text = "🔑 بمفتاح" if s.get("key") else "✅ بدون مفتاح"
    caption = f"{s.get('title', '')}\n{key_text}"

    if len(code) < 3500:
        await query.message.reply_text(f"{caption}\n\n`lua\n{code}\n```",
                                       parse_mode="Markdown")
    else:
        f = io.BytesIO(code.encode("utf-8"))
        f.name = "script.lua"
        await query.message.reply_document(f, caption=caption)


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_handler(CallbackQueryHandler(on_button, pattern=r"^s:"))
    app.run_polling()


if __name__ == "__main__":
    main()
