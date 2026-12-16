import io
import os
import html
import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters,
)

BOT_TOKEN = os.environ.get("9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM") or input("Paste bot token: ").strip()
API_URL = "https://scriptblox.com/api/script/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json",
}


async def search_scripts(name: str):
    async with httpx.AsyncClient(timeout=20, headers=HEADERS,
                                 follow_redirects=True) as client:
        r = await client.get(API_URL, params={"q": name, "max": 10})
        print(r.status_code, r.text[:200])
        if r.status_code != 200:
            raise RuntimeError(f"الموقع رجع الحالة {r.status_code}")
        data = r.json()
        return data.get("result", {}).get("scripts", [])[:3]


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
    except Exception as e:
        await update.message.reply_text(f"صار خطأ: {e}")
        return

    if not scripts:
        await update.message.reply_text("ما لقيت سكريبتات بهالاسم.")
        return

    context.user_data["scripts"] = scripts

    lines, buttons = [], []
    for i, s in enumerate(scripts):
        title = s.get("title") or "بدون اسم"
        key_text = "🔑 بمفتاح" if s.get("key") else "✅ بدون مفتاح"
        lines.append(f"{i + 1}. {title}\n   {key_text}")
        buttons.append([InlineKeyboardButton(title[:50], callback_data=f"s:{i}")])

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
    title = s.get("title") or ""
    key_text = "🔑 بمفتاح" if s.get("key") else "✅ بدون مفتاح"
    caption = f"{title}\n{key_text}"
    code = s.get("script")

    if not code:
        slug = s.get("slug", "")
        await query.message.reply_text(
            f"{caption}\n\nالكود ما جاء من الموقع، افتحه من هنا:\n"
            f"https://scriptblox.com/script/{slug}"
        )
        return

    if len(code) < 3500:
        await query.message.reply_text(
            f"{html.escape(caption)}\n\n<pre>{html.escape(code)}</pre>",
            parse_mode="HTML",
        )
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
