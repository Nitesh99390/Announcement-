import os
import time
import threading
from flask import Flask
import telebot

# ─── RENDER PORT BINDING SYSTEM ───
app = Flask('')

@app.route('/')
def home():
    return "GOD NOVEL VIP BOT IS ALIVE"

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# ─── TELEGRAM BOT CONFIGURATION ───
BOT_TOKEN = "8842397467:AAEDjEGhNUn3oLZz_jlWpy3FHCApL6fQdys"
ALLOWED_USER_ID = 6069200310

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown")

def generate_progress_bar(hours_left, total_hours=24):
    elapsed = total_hours - hours_left
    progress_ratio = max(0, min(1, elapsed / total_hours))
    bar_length = 10
    filled_blocks = int(progress_ratio * bar_length)
    empty_blocks = bar_length - filled_blocks
    # UI Upgrade: Urgent Color Blocks
    return "🟥" * filled_blocks + "⬛" * empty_blocks

def live_countdown_processor(chat_id, total_hours):
    total_seconds = total_hours * 60 * 60
    
    countdown_msg = bot.send_message(
        chat_id, 
        f"⏳ *SYSTEM INITIATED: {total_hours}H COUNTDOWN*"
    )
    
    while total_seconds > 0:
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        
        bar = generate_progress_bar(hours, total_hours=(total_hours if total_hours > 0 else 24))
        percentage = int((( (total_hours if total_hours > 0 else 24) - hours) / (total_hours if total_hours > 0 else 24)) * 100)
        
        # Premium Custom Interface
        text = (
            "✦ ━━━━━━ ❖ ━━━━━━ ✦\n"
            "🔥 🚨 *GOD NOVEL VIP UPGRADE* 🚨 🔥\n"
            "✦ ━━━━━━ ❖ ━━━━━━ ✦\n\n"
            "⚠️ *ATTENTION:* Yeh channel poori tarah *PRIVATE* hone ja raha hai. Free access hamesha ke liye band ho jayega!\n\n"
            "⏳ *LIVE COUNTDOWN SYSTEM* ⏳\n"
            f"⏱️ `{hours:02d} HOURS : {minutes:02d} MINUTES`\n"
            f"📊 {bar} `{percentage}%`\n\n"
            "━━━━━━━━━━━━━━━━━━━\n"
            "💎 *UNLOCK VIP NETWORK NOW* 💎\n"
            "🔸 *Weekly:* `₹50`\n"
            "🔸 *Monthly:* `₹100` *(Best Value)*\n"
            "🔸 *Yearly:* `₹500`\n"
            "🔸 *Lifetime:* `₹1500` *(God Tier)*\n\n"
            "⚡ *ACTION REQUIRED:*\n"
            "Abhi DM karo aur apna spot secure karo warna updates miss karoge!\n"
            f"👉 [Click Here to Message Admin](tg://user?id={ALLOWED_USER_ID})"
        )
        
        try:
            bot.edit_message_text(text, chat_id, countdown_msg.message_id)
        except Exception:
            pass # Ignore identical text sync errors
            
        # Smart Dynamic Interval Switching
        if total_seconds > 3600:
            time.sleep(3600)
            total_seconds -= 3600
        else:
            time.sleep(60)
            total_seconds -= 60
            
    final_text = (
        "✦ ━━━━━━ ❖ ━━━━━━ ✦\n"
        "🔒 *CHANNEL IS NOW SECURED & PRIVATE!* 🔒\n"
        "✦ ━━━━━━ ❖ ━━━━━━ ✦\n\n"
        "🚫 Free updates is channel par ab poori tarah band ho chuke hain.\n\n"
        "Saare ongoing aur upcoming ultra-fast audio novels ab *VIP Network* mein shift kar diye gaye hain.\n\n"
        f"💎 Subscription lene ke liye direct message karein: [Contact Admin](tg://user?id={ALLOWED_USER_ID})"
    )
    bot.edit_message_text(final_text, chat_id, countdown_msg.message_id)

@bot.message_handler(commands=['startcountdown'])
def start_countdown_cmd(message):
    if message.from_user.id != ALLOWED_USER_ID: return
    
    args = message.text.split()
    hours = 24 # Default
    
    if len(args) > 1:
        try:
            hours = int(args[1])
        except ValueError:
            bot.reply_to(message, "❌ Invalid format. Use: `/startcountdown 18`")
            return
            
    bot.reply_to(message, f"🚀 Smart Countdown Active: {hours} Hours.")
    threading.Thread(target=live_countdown_processor, args=(message.chat.id, hours), daemon=True).start()

if __name__ == "__main__":
    print("🌐 Init Flask Server...")
    server_thread = threading.Thread(target=run_web_server)
    server_thread.daemon = True
    server_thread.start()
    
    print("✅ ENGINE DEPLOYED. Polling active.")
    bot.infinity_polling(skip_pending=True)
