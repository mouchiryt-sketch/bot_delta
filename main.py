import html
import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import cloudscraper

TOKEN = "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM"
CHAT_ID = None # ضع رقم حسابك في تيليجرام هنا، مثال: 123456789

bot = telebot.TeleBot(TOKEN)
bot.remove_webhook()

scraper = cloudscraper.create_scraper(
 browser={"browser": "chrome", "platform": "windows", "desktop": True}
)

user_search_results = {}
waiting_for_search = set()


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


def main_menu():
 markup = InlineKeyboardMarkup()
 markup.add(
 InlineKeyboardButton("🤖 البحث بالذكاء الاصطناعي", callback_data="ai_search")
 )
 return markup


def send_script_card(chat_id, user_id, index, message_id=None):
 scripts = user_search_results.get(user_id, [])
 if not scripts or index < 0 or index >= len(scripts):
 return

 item = scripts[index] or {}
 title = html.escape(str(item.get("title") or "بدون عنوان"))
 game_info = item.get("game") if isinstance(item.get("game"), dict) else {}
 game_name = html.escape(str(game_info.get("name") or "عام"))
 raw_code = str(item.get("script") or "لا يوجد كود متاح")
 views = item.get("views", 0)
 has_key = "نعم 🔑" if item.get("key") else "لا 🔓"
 verified = "نعم ✅" if item.get("verified") else "لا ❌"
 created_at = html.escape(str(item.get("createdAt") or "")[:10])

 image_path = str(game_info.get("imageUrl") or item.get("image") or "").strip()
 if image_path.startswith("/"):
 image_url = f"https://scriptblox.com{image_path}"
 elif image_path.startswith("http://") or image_path.startswith("https://"):
 image_url = image_path
 else:
 image_url = ""

 escaped_code = html.escape(raw_code)
 caption = (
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

 markup = InlineKeyboardMarkup(row_width=2)
 nav_buttons = []

 if index < len(scripts) - 1:
 nav_buttons.append(
 InlineKeyboardButton("⬅️ التالي", callback_data=f"nav_{index + 1}")
 )
 if index > 0:
 nav_buttons.append(
 InlineKeyboardButton("➡️ رجوع", callback_data=f"nav_{index - 1}")
 )

 if nav_buttons:
 markup.add(*nav_buttons)

 markup.add(InlineKeyboardButton("🤖 بحث جديد", callback_data="ai_search"))
 markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="close_card"))

 if message_id:
 try:
 bot.delete_message(chat_id, message_id)
 except Exception:
 pass

 if len(caption) > 3900:
 file_path = f"script_{user_id}_{index}.txt"
 try:
 with open(file_path, "w", encoding="utf-8") as f:
 f.write(raw_code)
 with open(file_path, "rb") as f:
 safe_caption = f"📜 {str(item.get('title') or 'script')[:120]} ({index + 1}/{len(scripts)})"
 bot.send_document(chat_id, f, caption=safe_caption, reply_markup=markup)
 finally:
 if os.path.exists(file_path):
 try:
 os.remove(file_path)
 except Exception:
 pass
 else:
 preview_link = f'<a href="{html.escape(image_url)}"></a>' if image_url else ""
 try:
 bot.send_message(
 chat_id,
 preview_link + caption,
 reply_markup=markup,
 parse_mode="HTML",
 disable_web_page_preview=False,
 )
 except Exception:
 bot.send_message(chat_id, caption, reply_markup=markup, parse_mode="HTML")


@bot.message_handler(commands=["start"])
def send_welcome(message):
 if message.from_user:
 waiting_for_search.discard(message.from_user.id)
 welcome_text = (
 "👋 <b>أهلاً بك في البوت الذكي لسكربتات روبلوكس!</b>\n\n"
 "اضغط على الزر بالأسفل للبدء:"
 )
 bot.send_message(
 message.chat.id, welcome_text, reply_markup=main_menu(), parse_mode="HTML"
 )


@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
 user_id = call.from_user.id if call.from_user else call.message.chat.id
 data = call.data or ""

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
 parse_mode="HTML",
 )
 except Exception:
 bot.send_message(
 call.message.chat.id,
 "🤖 <b>تم تفعيل البحث الذكي!</b>\n\n✍️ أرسل لي الآن <b>اسم الماب أو اللعبة</b>:",
 reply_markup=markup,
 parse_mode="HTML",
 )

 elif data == "cancel_search":
 waiting_for_search.discard(user_id)
 try:
 bot.edit_message_text(
 "👋 <b>أهلاً بك في البوت الذكي لسكربتات روبلوكس!</b>\n\nاضغط على الزر بالأسفل للبدء:",
 chat_id=call.message.chat.id,
 message_id=call.message.message_id,
 reply_markup=main_menu(),
 parse_mode="HTML",
 )
 except Exception:
 bot.send_message(
 call.message.chat.id,
 "👋 <b>أهلاً بك في البوت الذكي لسكربتات روبلوكس!</b>\n\nاضغط على الزر بالأسفل للبدء:",
 reply_markup=main_menu(),
 parse_mode="HTML",
 )

 elif data.startswith("nav_"):
 try:
 new_index = int(data.split("_", 1)[1])
 send_script_card(
 call.message.chat.id, user_id, new_index, message_id=call.message.message_id
 )
 except ValueError:
 pass

 elif data == "close_card":
 try:
 bot.delete_message(call.message.chat.id, call.message.message_id)
 except Exception:
 pass

 try:
 bot.answer_callback_query(call.id)
 except Exception:
 pass


@bot.message_handler(content_types=["text"])
def handle_text(message):
 user_id = message.from_user.id if message.from_user else message.chat.id
 query = (message.text or "").strip()

 if not query or query.startswith("/"):
 return

 if user_id not in waiting_for_search:
 bot.reply_to(
 message,
 "⚠️ للبحث عن سكربت، اضغط على زر <b>(🤖 البحث بالذكاء الاصطناعي)</b> أولاً:",
 reply_markup=main_menu(),
 parse_mode="HTML",
 )
 return

 waiting_for_search.discard(user_id)
 wait_msg = bot.reply_to(
 message,
 f"🤖 جاري البحث الذكي عن <b>{html.escape(query)}</b>...",
 parse_mode="HTML",
 )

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

 markup_back = InlineKeyboardMarkup()
 markup_back.add(InlineKeyboardButton("🤖 بحث جديد", callback_data="ai_search"))

 if not isinstance(data, dict):
 bot.edit_message_text(
 f"⚠️ تعذر جلب البيانات.\nالسبب: <code>{html.escape(last_error[:300])}</code>",
 chat_id=message.chat.id,
 message_id=wait_msg.message_id,
 reply_markup=markup_back,
 parse_mode="HTML",
 )
 return

 result_obj = data.get("result") if isinstance(data.get("result"), dict) else {}
 scripts = result_obj.get("scripts") if isinstance(result_obj.get("scripts"), list) else []

 if not scripts:
 bot.edit_message_text(
 "❌ لم أجد أي سكربتات مطابقة لاسم هذا الماب.",
 chat_id=message.chat.id,
 message_id=wait_msg.message_id,
 reply_markup=markup_back,
 )
 return

 user_search_results[user_id] = scripts
 try:
 bot.delete_message(message.chat.id, wait_msg.message_id)
 except Exception:
 pass
 send_script_card(message.chat.id, user_id, 0)


if __name__ == "__main__":
 notify_startup()
 bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
