import html
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import cloudscraper

TOKEN = "9175320068:AAH54xK49MKwwTFt_VkJj_HKOJkdnimihMM"
bot = telebot.TeleBot(TOKEN)

scraper = cloudscraper.create_scraper(
 browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True}
)

user_search_results = {} # لحفظ قائمة النتائج لكل مستخدم للتنقل بينها
waiting_for_search = set()

# --- القائمة الرئيسية ---
def main_menu():
 markup = InlineKeyboardMarkup()
 markup.add(InlineKeyboardButton("🤖 البحث بالذكاء الاصطناعي", callback_data="ai_search"))
 return markup

# --- دالة بناء وعرض بطاقة السكربت مع الصورة والأزرار ---
def send_script_card(chat_id, user_id, index, message_id=None):
 scripts = user_search_results.get(user_id, [])
 if not scripts or index < 0 or index >= len(scripts):
 return

 item = scripts[index]
 title = html.escape(item.get("title", "بدون عنوان"))
 game_info = item.get("game", {})
 game_name = html.escape(game_info.get("name", "عام"))
 raw_code = item.get("script", "لا يوجد كود متاح")
 views = item.get("views", 0)
 has_key = "نعم 🔑" if item.get("key") else "لا 🔓"
 verified = "نعم ✅" if item.get("verified") else "لا ❌"
 created_at = item.get("createdAt", "")[:10] # استخراج التاريخ فقط

 # تجهيز رابط الصورة من ScriptBlox
 image_path = game_info.get("imageUrl", "")
 if image_path.startswith("/"):
 image_url = f"https://scriptblox.com{image_path}"
 elif image_path.startswith("http"):
 image_url = image_path
 else:
 image_url = ""

 # تنسيق النص بنفس شكل الصورة تماماً
 caption = (
 f"🔹 <b>العنوان:</b> {title}\n"
 f"🎮 <b>الماب:</b> {game_name}\n"
 f"🔐 <b>نظام مفاتيح:</b> {has_key}\n"
 f"✅ <b>تم التحقق:</b> {verified}\n"
 f"👁 <b>مشاهدات:</b> {views}\n"
 f"🕒 <b>تاريخ النشر:</b> {created_at}\n\n"
 f"📜 <b>السكربت:</b>\n"
 f"<pre><code class=\"language-lua\">{html.escape(raw_code)}</code></pre>"
 )

 # بناء أزرار التنقل (التالي / رجوع / بحث جديد / إغلاق)
 markup = InlineKeyboardMarkup(row_width=2)
 nav_buttons = []
 
 if index < len(scripts) - 1:
 nav_buttons.append(InlineKeyboardButton("⬅️ التالي", callback_data=f"nav_{index + 1}"))
 if index > 0:
 nav_buttons.append(InlineKeyboardButton("➡️ رجوع", callback_data=f"nav_{index - 1}"))
 
 if nav_buttons:
 markup.add(*nav_buttons)

 markup.add(InlineKeyboardButton("🤖 بحث جديد", callback_data="ai_search"))
 markup.add(InlineKeyboardButton("❌ إغلاق", callback_data="close_card"))

 # حذف الرسالة القديمة إذا كان المستخدم يتنقل بين الصفحات
 if message_id:
 try:
 bot.delete_message(chat_id, message_id)
 except Exception:
 pass

 # إرسال الصورة مع الكود (أو رسالة نصية إذا كان الكود طويلاً جداً)
 if image_url and len(caption) <= 1024:
 try:
 bot.send_photo(chat_id, photo=image_url, caption=caption, reply_markup=markup, parse_mode="HTML")
 return
 except Exception:
 pass

 # في حال عدم وجود صورة أو كان الكود أطول من حد الصورة (1024 حرف)
 if len(caption) > 4000:
 with open("script.txt", "w", encoding="utf-8") as f:
 f.write(raw_code)
 with open("script.txt", "rb") as f:
 bot.send_document(chat_id, f, caption=f"📜 {item.get('title', 'script')}", reply_markup=markup)
 else:
 # إضافة معاينة رابط الصورة في الأعلى ليظهر البانر تحت الرسالة كما في صورتك
 preview_link = f'<a href="{image_url}"></a>' if image_url else ""
 bot.send_message(chat_id, preview_link + caption, reply_markup=markup, parse_mode="HTML")

# 1. رسالة البداية
@bot.message_handler(commands=['start'])
def send_welcome(message):
 waiting_for_search.discard(message.from_user.id)
 welcome_text = (
 "👋 <b>أهلاً بك في البوت الذكي لسكربتات روبلوكس!</b>\n\n"
 "اضغط على الزر بالأسفل للبدء:"
 )
 bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu(), parse_mode="HTML")

# 2. التعامل مع الأزرار
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
 user_id = call.from_user.id
 data = call.data

 if data == "ai_search":
 waiting_for_search.add(user_id)
 markup = InlineKeyboardMarkup()
 markup.add(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_search"))
 
 # إذا ضغط "بحث جديد" من بطاقة فيها صورة، نرسل رسالة جديدة بدل التعديل
 if call.message.photo:
 bot.send_message(
 call.message.chat.id,
 "🤖 <b>تم تفعيل البحث الذكي!</b>\n\n✍️ أرسل لي الآن <b>اسم الماب أو اللعبة</b>:",
 reply_markup=markup,
 parse_mode="HTML"
 )
 else:
 bot.edit_message_text(
 "🤖 <b>تم تفعيل البحث الذكي!</b>\n\n✍️ أرسل لي الآن <b>اسم الماب أو اللعبة</b>:",
 chat_id=call.message.chat.id,
 message_id=call.message.message_id,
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

# 3. استقبال اسم الماب والبحث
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

 # المسارات الصحيحة والكاملة للبحث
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

 # حفظ النتائج للمستخدم وعرض أول سكربت مباشرة مع صورته
 user_search_results[user_id] = scripts
 bot.delete_message(message.chat.id, wait_msg.message_id)
 send_script_card(message.chat.id, user_id, 0)

bot.infinity_polling()
