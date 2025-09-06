import telebot
from telebot import types
from instagrapi import Client

# 🔑 Telegram bot token
BOT_TOKEN = "7648214220:AAGm1iqcmZ46qhY1KpsyKEemQDjn9Uctp_E"
bot = telebot.TeleBot(BOT_TOKEN)

# Temporary storage for sessionid
user_sessions = {}

# 🚀 Start command
@bot.message_handler(commands=["start"])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("🔑 Set SessionID")
    markup.add(btn1)
    bot.send_message(message.chat.id, "🤖 Bot started!\n\nUse the button below 👇", reply_markup=markup)

# 📌 When user clicks "Set SessionID"
@bot.message_handler(func=lambda m: m.text == "🔑 Set SessionID")
def ask_session(message):
    bot.send_message(message.chat.id, "Please send your Instagram SESSIONID in this format:\n\n/session YOUR_SESSIONID")

# 📌 Handle session command
@bot.message_handler(commands=["session"])
def save_session(message):
    try:
        sessionid = message.text.split(" ", 1)[1].strip()
        cl = Client()
        cl.login_by_sessionid(sessionid)
        username = cl.account_info().username
        user_sessions[message.chat.id] = {"client": cl, "sessionid": sessionid}
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn1 = types.KeyboardButton("🚀 Start Unfollowing")
        markup.add(btn1)
        
        bot.send_message(message.chat.id, f"✅ Logged in as **{username}**", reply_markup=markup, parse_mode="Markdown")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Login failed: {str(e)}")

# 📌 Start unfollowing
@bot.message_handler(func=lambda m: m.text == "🚀 Start Unfollowing")
def unfollow_people(message):
    if message.chat.id not in user_sessions:
        bot.send_message(message.chat.id, "⚠️ Please set your SessionID first using /session")
        return

    cl = user_sessions[message.chat.id]["client"]
    following = cl.user_following(cl.user_id)
    
    bot.send_message(message.chat.id, f"👉 You are following {len(following)} accounts.\nStarting unfollow...")

    count = 0
    for user_id, user in following.items():
        cl.user_unfollow(user_id)
        count += 1
        if count % 20 == 0:  # Report every 20 unfollows
            bot.send_message(message.chat.id, f"✅ Unfollowed {count} people so far...")

    bot.send_message(message.chat.id, f"🎉 Done! Unfollowed total {count} accounts.")

# 🚀 Run bot
print("🤖 Telegram bot started!")
bot.infinity_polling()
