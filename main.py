import html
import os
import re
import telebot
from telebot.types import (
    BotCommand,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    MenuButtonCommands,
)
import cloudscraper
import link_generator as LG

# ضع التوكن في متغير بيئة BOT_TOKEN (لا تكتبه داخل الكود)
TOKEN = "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM"
if not TOKEN:
    raise SystemExit("ضع توكن البوت الجديد في متغير البيئة BOT_TOKEN أولاً.")
CHAT_ID = 8507769505

SEARCH_BTN_TEXT = "🔍 البحث بالذكاء الاصطناعي"
HELP_BTN_TEXT = "ℹ️ شرح بوت"
REPORT_BTN_TEXT = "📩 إرسال بلاغ"
HACKS_BTN_TEXT = "🎮 هاكات روبلوكس"
SCRIPTS_BTN_TEXT = "🛠 سكربتات مفيدة"
BYPASS_BTN_TEXT = "🔓 تجاوز مفتاح دلتا"

# السكربتات المفيدة: (المفتاح، نص الزر، محتوى السكربت)
# الترتيب هنا هو نفس ترتيب الأزرار في القائمة (زرّان في كل صف)
USEFUL_SCRIPTS = [
    ("fly", "✈️ طيران",
     'loadstring(game:HttpGet("https://raw.githubusercontent.com/MrLamon/MLamon-Hub/refs/heads/main/Protected_8230641029096510.txt"))()'),
    ("emotes", "💃 رقصات",
     'loadstring(game:HttpGet("https://rawscripts.net/raw/Universal-Script-Free-All-Emotes-102066"))()'),
