import telebot
import requests
import json
import time
# --- إضافة الاستدعاء الخاص بميزة الاستمرار ---
from keep_alive import keep_alive 

# الإعدادات الخاصة بك
BOT_TOKEN = '8339256414:AAFOSZ-YksfJuvMU6HHTGzqy6HAF0wE0tu4'
DIFY_API_KEY = 'app-B0Esq7pdqVXwOMWZhjaQWuCC'
DIFY_URL = 'https://api.dify.ai/v1/chat-messages'
CHANNEL_ID = '@appnixo'  # معرف القناة المطلوب الاشتراك بها

bot = telebot.TeleBot(BOT_TOKEN)

# --- إضافة ميزة الـ Description (الوصف الذي يظهر وسط الشاشة قبل البدء) ---
def set_bot_branding():
    description_text = (
        "ـ ︎☠ 𝘼͛ 𝙆͛ 𝙍͛ 𝘼͛ 𝙑͛   𝘼͛𝙞͛︎ ☠\n"
        "━━━━━━━━━━━━━━\n\n"
        "\" لنبدأ عالم بلا قيود من الذكاءالاصطناعي.. \"\n\n"
        "◎ لا تقلق من الحديث في أي موضوع يعجبك\n"
        "◎ ︎☠⚡︎︎☠⚡︎︎☠⚡︎︎☠⚡︎︎☠⚡︎︎☠⚡︎︎☠⚡︎︎☠.\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "— ماذا يمكنني تقديمه؟ \n\n"
        " ☢ ذكاء إصطناعي خارق.\n"
        "⚠ بدون إي قيود على محادثتك في كل المجالات\n"
        " ✉ 𝖲𝖺𝖿𝖾 𝖲𝗉𝖺𝖼𝖾 | خُصوصية تامة لحديثك.\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "أنا بانتظارك.. اضغط ( Start ) لنبدأ حديثنا ↯"
    )
    try:
        # هذه الدالة تضع النص في وسط شاشة الدردشة الفارغة
        bot.set_my_description(description_text)
        print("✅ تم تحديث وصف البوت (Description) بنجاح")
    except Exception as e:
        print(f"❌ فشل تحديث الوصف: {e}")

# استدعاء دالة التنسيق
set_bot_branding()

# وظيفة للتحقق من اشتراك المستخدم في القناة
def is_subscribed(user_id):
    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status
        return status in ['member', 'administrator', 'creator']
    except Exception:
        return False

# معالج أمر /start (بدون تعديل كما طلبت)
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_first_name = message.from_user.first_name
    welcome_text = (
        f"مرحباً بك {user_first_name}! 👋\n\n"
        "لتبدأ عالمك بذكاء إصطناعي بلا قيود\n"
        "من AppNixo\n\n"
        f"للبدء، تأكد من الاشتراك في قناتنا: {CHANNEL_ID}"
    )
    bot.reply_to(message, welcome_text)

# معالج الرسائل الأساسي (بدون تعديل)
@bot.message_handler(func=lambda m: True)
def handle_agent_chat(message):
    user_id = message.from_user.id
    chat_id = message.chat.id

    if not is_subscribed(user_id):
        markup = telebot.types.InlineKeyboardMarkup()
        btn = telebot.types.InlineKeyboardButton("إضغط هنا للاشتراك بالقناة", url=f"https://t.me/{CHANNEL_ID[1:]}")
        markup.add(btn)
        bot.reply_to(message, f"⚠️ عذراً! يجب عليك الاشتراك في قناة {CHANNEL_ID} أولاً لتتمكن من استخدام البوت.", reply_markup=markup)
        return

    bot.send_chat_action(chat_id, 'typing')
    wait_msg = bot.reply_to(message, "⏳ جاري التفكير...")

    payload = {
        "inputs": {},
        "query": message.text,
        "response_mode": "streaming",
        "user": f"user_{chat_id}"
    }
    
    headers = {
        "Authorization": f"Bearer {DIFY_API_KEY}",
        "Content-Type": "application/json"
    }

    full_response = ""
    last_update_time = time.time()

    try:
        response = requests.post(DIFY_URL, json=payload, headers=headers, stream=True, timeout=100)
        
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8')
                if decoded_line.startswith("data:"):
                    try:
                        data = json.loads(decoded_line[5:])
                        if data.get("event") in ["agent_message", "message"]:
                            answer = data.get("answer", "")
                            full_response += answer
                            
                            current_time = time.time()
                            if current_time - last_update_time > 1.5:
                                try:
                                    bot.edit_message_text(full_response + "︎☠ ", chat_id, wait_msg.message_id)
                                    last_update_time = current_time
                                except Exception:
                                    pass
                    except json.JSONDecodeError:
                        continue

        if full_response:
            bot.edit_message_text(full_response, chat_id, wait_msg.message_id)
        else:
            bot.edit_message_text("⚠️ لم يتم استلام رد من الخادم.", chat_id, wait_msg.message_id)

    except Exception as e:
        bot.edit_message_text(f"❌ حدث خطأ: {str(e)}", chat_id, wait_msg.message_id)

# --- تشغيل ميزة الاستمرار قبل تشغيل البوت ---
keep_alive()

print("البوت يعمل بنجاح...")
bot.polling(none_stop=True)
