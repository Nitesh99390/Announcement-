import os
import time
import threading
import datetime
from flask import Flask
import telebot
from telebot import types

# ╔══════════════════════════════════════════════════════════╗
# ║       🔱 GOD NOVEL VIP BOT — v4.0 BAAP EDITION 🔱        ║
# ║   Multi-Chat | Pause/Resume | Scheduler | No Channel ID  ║
# ╚══════════════════════════════════════════════════════════╝

app = Flask('')

@app.route('/')
def home():
    return """
    <html><body style="margin:0;background:#0a0a0a;display:flex;align-items:center;
    justify-content:center;height:100vh;font-family:monospace;">
    <div style="text-align:center;color:#FFD700;border:2px solid #FFD700;
    padding:40px;border-radius:10px;box-shadow:0 0 30px #FFD70055">
      <h1 style="margin:0">🔱 GOD NOVEL VIP BOT</h1>
      <h2 style="color:#00FF88;margin:10px 0">✅ ONLINE — v4.0 BAAP EDITION</h2>
      <p style="color:#aaa;margin:0">Multi-Chat | No Channel ID Needed</p>
    </div></body></html>
    """

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# ══════════════════════════════════════════════
#           🔐 ENVIRONMENT VARIABLES
# ══════════════════════════════════════════════
BOT_TOKEN       = os.environ.get("BOT_TOKEN")
ALLOWED_USER_ID = int(os.environ.get("ALLOWED_USER_ID", 6069200310))
# ✅ NO CHANNEL_USERNAME needed — bot works in ANY chat automatically

if not BOT_TOKEN:
    print("❌ BOT_TOKEN missing in environment!")
    exit()

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown")

# ══════════════════════════════════════════════
#         📦 GLOBAL STATE
# ══════════════════════════════════════════════
# { chat_id: { stop, pause, msg_id, total, left, title } }
active_countdowns = {}

# [ { chat_id, hours, title, fire_at } ]
scheduled_jobs = []

# ══════════════════════════════════════════════
#              🎨 VISUAL HELPERS
# ══════════════════════════════════════════════

TICK_ICONS = ["🔥", "⚡", "💥", "🌟", "🔱", "👑"]

def get_urgency(ratio_left: float):
    if ratio_left <= 0.03: return "🔴", "🚨 LAST SECONDS — ABHI YA KABHI NAHI!"
    if ratio_left <= 0.08: return "🔴", "🚨 LAST CHANCE — DOOR BAND HO RAHA HAI!"
    if ratio_left <= 0.16: return "🟠", "⚠️ SIRF KUCH GHANTE BACHE — JALDI KAR!"
    if ratio_left <= 0.33: return "🟡", "⏳ HALF TIME GUZAR GAYI — MAT RUKO!"
    if ratio_left <= 0.66: return "🟡", "⚡ JALDI KARO — OFFER KHATAM HO RAHA HAI"
    return "🟢", "✅ OFFER ABHI ACTIVE HAI — PAR JALDI KAR"

def build_bar(ratio_elapsed: float, length: int = 15) -> str:
    filled = int(ratio_elapsed * length)
    return "`" + "█" * filled + "░" * (length - filled) + "`"

def fmt_time(secs: int) -> str:
    h, rem = divmod(max(0, secs), 3600)
    m, s   = divmod(rem, 60)
    parts  = []
    if h: parts.append(f"{h:02d}h")
    if m or h: parts.append(f"{m:02d}m")
    parts.append(f"{s:02d}s")
    return "`" + " ".join(parts) + "`"

def deadline_str(secs_left: int) -> str:
    dt = datetime.datetime.now() + datetime.timedelta(seconds=secs_left)
    return dt.strftime("`%d %b %Y — %I:%M:%S %p`")

def admin_link() -> str:
    return f"[💬 Admin ko DM Karo](tg://user?id={ALLOWED_USER_ID})"

# ══════════════════════════════════════════════
#           📨 MESSAGE BUILDERS
# ══════════════════════════════════════════════

def build_countdown_msg(data: dict, tick: int) -> str:
    left   = data["left"]
    total  = data["total"]
    title  = data.get("title", "GOD NOVEL VIP")
    paused = data.get("pause", False)

    ratio_elapsed = max(0.0, min(1.0, (total - left) / total))
    ratio_left    = 1.0 - ratio_elapsed
    pct           = int(ratio_elapsed * 100)

    dot, urgency_label = get_urgency(ratio_left)
    bar  = build_bar(ratio_elapsed)
    icon = TICK_ICONS[tick % len(TICK_ICONS)]
    pause_line = "\n⏸ *COUNTDOWN PAUSED BY ADMIN*\n" if paused else ""

    return (
        f"{icon} *{'━'*9} {title} {'━'*9}* {icon}\n"
        f"{pause_line}\n"
        f"{dot} *STATUS:* {urgency_label}\n\n"
        f"⏱ *TIME LEFT:*  {fmt_time(left)}\n"
        f"🏁 *CLOSES AT:* {deadline_str(left)}\n"
        f"📊 *PROGRESS:*  {bar} `{pct}%`\n\n"
        f"{'═'*28}\n"
        f"⚠️ *Yeh channel poori tarah PRIVATE hone wala hai!*\n"
        f"Free access hamesha ke liye *BAND* ho jayega.\n"
        f"{'═'*28}\n\n"
        f"💎 *VIP NETWORK — PLANS*\n"
        f"┌ 🗓  *Weekly*    →  `₹50`\n"
        f"├ 📅  *Monthly*   →  `₹100`  ⭐ Best Value\n"
        f"├ 📆  *Yearly*    →  `₹500`\n"
        f"└ 👑  *Lifetime*  →  `₹1500`  🔱 God Tier\n\n"
        f"{'═'*28}\n"
        f"🚀 *Spot abhi secure karo — baad mein mat rona!*\n"
        f"{admin_link()}\n\n"
        f"_⚡ Auto-update | v4.0 Baap Edition_"
    )

def build_final_msg(title: str) -> str:
    return (
        f"🔒 *{'═'*10} LOCK HO GAYA {'═'*10}* 🔒\n\n"
        f"🚫 *{title}* par free access ab\n"
        f"*PERMANENTLY BAND* ho chuka hai.\n\n"
        f"{'═'*28}\n"
        f"📦 Saare audio novels ab sirf\n"
        f"👑 *GOD NOVEL VIP NETWORK* mein hain.\n\n"
        f"⏰ Jinhone abhi tak join nahi kiya —\n"
        f"*unka content access gone forever.*\n"
        f"{'═'*28}\n\n"
        f"💎 *VIP lene ke liye abhi contact karo:*\n"
        f"{admin_link()}\n\n"
        f"_Deri mat karo — spots limited hain!_ 🔱"
    )

def build_paused_msg(data: dict) -> str:
    left  = data["left"]
    total = data["total"]
    pct   = int(((total - left) / total) * 100)
    return (
        f"⏸ *COUNTDOWN PAUSED*\n\n"
        f"⏱ Frozen at: {fmt_time(left)}\n"
        f"📊 Progress: `{pct}%` complete\n\n"
        f"_Admin ne pause kiya._\n"
        f"_`/resumecountdown` se resume karo._"
    )

# ══════════════════════════════════════════════
#            ⌨️ INLINE KEYBOARDS
# ══════════════════════════════════════════════

def kb_live() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton(
        "💬 VIP Lene ke Liye Admin ko DM Karo 👆",
        url=f"tg://user?id={ALLOWED_USER_ID}"
    ))
    return kb

def kb_final() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton(
        "🔱 VIP Access Abhi Lo — Click Here",
        url=f"tg://user?id={ALLOWED_USER_ID}"
    ))
    return kb

# ══════════════════════════════════════════════
#         🔄 CORE COUNTDOWN ENGINE
# ══════════════════════════════════════════════

def countdown_engine(chat_id: int, total_hours: float, title: str):
    total_secs = int(total_hours * 3600)

    try:
        init = bot.send_message(
            chat_id,
            f"🔱 *{title}*\n\n⚙️ Countdown engine starting...\n"
            f"⏱ Duration: `{total_hours}h`\n\n_Initializing..._"
        )
    except Exception as e:
        print(f"[ENGINE] Failed init msg for {chat_id}: {e}")
        return

    active_countdowns[chat_id] = {
        "stop":   False,
        "pause":  False,
        "msg_id": init.message_id,
        "total":  total_secs,
        "left":   total_secs,
        "title":  title,
    }

    tick = 0

    while True:
        state = active_countdowns.get(chat_id)
        if not state or state["left"] <= 0:
            break

        if state["stop"]:
            try:
                bot.edit_message_text(
                    f"🛑 *Countdown '{title}' stopped by admin.*",
                    chat_id, state["msg_id"]
                )
            except Exception:
                pass
            active_countdowns.pop(chat_id, None)
            return

        if state["pause"]:
            try:
                bot.edit_message_text(
                    build_paused_msg(state),
                    chat_id, state["msg_id"],
                    reply_markup=kb_live()
                )
            except Exception:
                pass
            time.sleep(5)
            continue

        try:
            bot.edit_message_text(
                build_countdown_msg(state, tick),
                chat_id, state["msg_id"],
                reply_markup=kb_live()
            )
        except Exception:
            pass

        tick += 1
        left = state["left"]

        if left > 7200:   sleep = 3600
        elif left > 1800: sleep = 900
        elif left > 600:  sleep = 300
        elif left > 120:  sleep = 60
        elif left > 30:   sleep = 15
        else:             sleep = 5

        time.sleep(sleep)

        state = active_countdowns.get(chat_id)
        if not state:
            return
        if not state["pause"]:
            active_countdowns[chat_id]["left"] = max(0, left - sleep)

    state = active_countdowns.get(chat_id)
    if state:
        try:
            bot.edit_message_text(
                build_final_msg(state["title"]),
                chat_id, state["msg_id"],
                reply_markup=kb_final()
            )
        except Exception:
            pass
    active_countdowns.pop(chat_id, None)

# ══════════════════════════════════════════════
#          🗓 SCHEDULER ENGINE
# ══════════════════════════════════════════════

def scheduler_engine():
    while True:
        now = time.time()
        for job in scheduled_jobs[:]:
            if now >= job["fire_at"]:
                scheduled_jobs.remove(job)
                cid   = job["chat_id"]
                hrs   = job["hours"]
                title = job.get("title", "GOD NOVEL VIP")
                if cid not in active_countdowns:
                    threading.Thread(
                        target=countdown_engine,
                        args=(cid, hrs, title),
                        daemon=True
                    ).start()
                    try:
                        bot.send_message(
                            cid,
                            f"⏰ *Scheduled countdown shuru ho gaya!*\n"
                            f"🔱 Title: `{title}`\n⏱ Duration: `{hrs}h`"
                        )
                    except Exception:
                        pass
        time.sleep(30)

# ══════════════════════════════════════════════
#               🤖 BOT COMMANDS
# ══════════════════════════════════════════════

def is_admin(msg) -> bool:
    return msg.from_user.id == ALLOWED_USER_ID

# ── /startcountdown [hours] [title] ─────────────
@bot.message_handler(commands=['startcountdown'])
def cmd_start(message):
    if not is_admin(message): return
    parts = message.text.split(None, 2)
    hours = 24.0
    title = "GOD NOVEL VIP"
    if len(parts) >= 2:
        try:
            hours = float(parts[1])
            if hours <= 0: raise ValueError
        except ValueError:
            bot.reply_to(message, "❌ Format galat!\nUse: `/startcountdown 18` ya `/startcountdown 6 My Channel`")
            return
    if len(parts) >= 3:
        title = parts[2].strip()

    cid = message.chat.id
    if cid in active_countdowns:
        bot.reply_to(message,
            "⚠️ *Countdown pehle se chal raha hai yahan!*\n"
            "`/stopcountdown` karo pehle."
        )
        return

    bot.reply_to(message,
        f"🚀 *Countdown LIVE!*\n"
        f"🔱 Title: `{title}`\n"
        f"⏱ Duration: `{hours}h`\n\n"
        f"_Works in any chat — no channel ID needed!_ ✅"
    )
    threading.Thread(
        target=countdown_engine,
        args=(cid, hours, title),
        daemon=True
    ).start()

# ── /stopcountdown ───────────────────────────────
@bot.message_handler(commands=['stopcountdown'])
def cmd_stop(message):
    if not is_admin(message): return
    cid = message.chat.id
    if cid in active_countdowns:
        active_countdowns[cid]["stop"] = True
        bot.reply_to(message, "🛑 *Stop signal sent. Countdown band ho raha hai...*")
    else:
        bot.reply_to(message, "ℹ️ Is chat mein koi countdown nahi chal raha.")

# ── /pausecountdown ──────────────────────────────
@bot.message_handler(commands=['pausecountdown'])
def cmd_pause(message):
    if not is_admin(message): return
    cid = message.chat.id
    if cid in active_countdowns and not active_countdowns[cid]["pause"]:
        active_countdowns[cid]["pause"] = True
        bot.reply_to(message, "⏸ *Countdown PAUSED.*\n`/resumecountdown` se resume karo.")
    else:
        bot.reply_to(message, "ℹ️ Pause nahi ho sakta — ya countdown nahi, ya pehle se paused.")

# ── /resumecountdown ─────────────────────────────
@bot.message_handler(commands=['resumecountdown'])
def cmd_resume(message):
    if not is_admin(message): return
    cid = message.chat.id
    if cid in active_countdowns and active_countdowns[cid]["pause"]:
        active_countdowns[cid]["pause"] = False
        bot.reply_to(message, "▶️ *Countdown RESUMED!* Timer dobara chal raha hai.")
    else:
        bot.reply_to(message, "ℹ️ Koi paused countdown nahi mila.")

# ── /extendcountdown [hours] ─────────────────────
@bot.message_handler(commands=['extendcountdown'])
def cmd_extend(message):
    if not is_admin(message): return
    cid   = message.chat.id
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, "Usage: `/extendcountdown 2`")
        return
    try:
        extra_h = float(parts[1])
        if extra_h <= 0: raise ValueError
    except ValueError:
        bot.reply_to(message, "❌ Valid number dalo. Example: `/extendcountdown 3`")
        return

    if cid in active_countdowns:
        extra_s = int(extra_h * 3600)
        active_countdowns[cid]["left"]  += extra_s
        active_countdowns[cid]["total"] += extra_s
        bot.reply_to(message,
            f"⏩ *`{extra_h}h` add kar diya!*\n"
            f"New time left: {fmt_time(active_countdowns[cid]['left'])}"
        )
    else:
        bot.reply_to(message, "ℹ️ Koi active countdown nahi mila.")

# ── /schedulecountdown [delay_h] [duration_h] [title] ──
@bot.message_handler(commands=['schedulecountdown'])
def cmd_schedule(message):
    if not is_admin(message): return
    parts = message.text.split(None, 3)
    if len(parts) < 3:
        bot.reply_to(message,
            "Usage:\n`/schedulecountdown 2 24 My Channel`\n"
            "_(2 ghante baad 24h countdown shuru hoga)_"
        )
        return
    try:
        delay_h    = float(parts[1])
        duration_h = float(parts[2])
        title      = parts[3].strip() if len(parts) > 3 else "GOD NOVEL VIP"
    except ValueError:
        bot.reply_to(message, "❌ Format: `/schedulecountdown 2 24 Title`")
        return

    fire_at = time.time() + delay_h * 3600
    fire_dt = datetime.datetime.now() + datetime.timedelta(hours=delay_h)
    scheduled_jobs.append({
        "chat_id": message.chat.id,
        "hours":   duration_h,
        "title":   title,
        "fire_at": fire_at,
    })
    bot.reply_to(message,
        f"📅 *Countdown scheduled!*\n"
        f"🕐 Starts: `{fire_dt.strftime('%d %b, %I:%M %p')}`\n"
        f"⏱ Duration: `{duration_h}h`\n"
        f"🔱 Title: `{title}`"
    )

# ── /status ──────────────────────────────────────
@bot.message_handler(commands=['status'])
def cmd_status(message):
    if not is_admin(message): return
    cid   = message.chat.id
    lines = [f"📊 *BOT STATUS — v4.0*\n"]

    if cid in active_countdowns:
        d   = active_countdowns[cid]
        pct = int(((d['total'] - d['left']) / d['total']) * 100)
        lines.append(
            f"▶️ *Active:* `{d['title']}`\n"
            f"⏱ Left: {fmt_time(d['left'])}\n"
            f"📊 Done: `{pct}%`\n"
            f"⏸ Paused: `{d['pause']}`\n"
            f"🆔 Msg: `{d['msg_id']}`"
        )
    else:
        lines.append("😴 Koi active countdown nahi.")

    if scheduled_jobs:
        lines.append(f"\n📅 *Scheduled: `{len(scheduled_jobs)}`*")
        for j in scheduled_jobs[:3]:
            fd = datetime.datetime.fromtimestamp(j["fire_at"])
            lines.append(f"  • `{j['title']}` @ `{fd.strftime('%d %b %I:%M %p')}`")

    bot.reply_to(message, "\n".join(lines))

# ── /announce [message] ──────────────────────────
@bot.message_handler(commands=['announce'])
def cmd_announce(message):
    if not is_admin(message): return
    parts = message.text.split(None, 1)
    if len(parts) < 2:
        bot.reply_to(message, "Usage: `/announce Aapka message yahan`")
        return
    content = parts[1]
    bot.send_message(
        message.chat.id,
        f"📢 *ANNOUNCEMENT*\n{'═'*22}\n\n{content}\n\n{'═'*22}\n"
        f"_{admin_link()}_"
    )

# ── /vip ─────────────────────────────────────────
@bot.message_handler(commands=['vip'])
def cmd_vip(message):
    text = (
        f"🔱 *GOD NOVEL VIP — FULL PLANS*\n\n"
        f"┌ 🗓  *Weekly*    →  `₹50`\n"
        f"├ 📅  *Monthly*   →  `₹100`  ⭐ Best Value\n"
        f"├ 📆  *Yearly*    →  `₹500`\n"
        f"└ 👑  *Lifetime*  →  `₹1500`  🔱 God Tier\n\n"
        f"📩 Kisi bhi plan ke liye DM karo!\n"
        f"{admin_link()}"
    )
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(
        "💬 Admin ko DM Karo — VIP Lo Abhi",
        url=f"tg://user?id={ALLOWED_USER_ID}"
    ))
    bot.send_message(message.chat.id, text, reply_markup=kb)

# ── /help / /start ────────────────────────────────
@bot.message_handler(commands=['help', 'start'])
def cmd_help(message):
    text = (
        f"🔱 *GOD NOVEL VIP BOT — v4.0 BAAP EDITION*\n"
        f"{'═'*30}\n\n"
        f"*⚡ COUNTDOWN COMMANDS:*\n"
        f"▸ `/startcountdown [hrs] [title]`\n"
        f"▸ `/stopcountdown`\n"
        f"▸ `/pausecountdown`\n"
        f"▸ `/resumecountdown`\n"
        f"▸ `/extendcountdown [hrs]`\n"
        f"▸ `/schedulecountdown [delay] [dur] [title]`\n\n"
        f"*📊 INFO & TOOLS:*\n"
        f"▸ `/status` — Active countdown info\n"
        f"▸ `/vip` — Plans dikhao\n"
        f"▸ `/announce [msg]` — Announcement bhejo\n\n"
        f"{'═'*30}\n"
        f"✅ *Kisi bhi chat / group / channel mein kaam karta hai!*\n"
        f"_Koi channel ID dalne ki zarurat nahi._\n\n"
        f"_Sab commands sirf admin ke liye._ 🔐"
    )
    bot.send_message(message.chat.id, text)

# ── Catch-all ─────────────────────────────────────
@bot.message_handler(func=lambda m: True)
def handle_unknown(message):
    if message.from_user.id == ALLOWED_USER_ID:
        bot.reply_to(message, "❓ Unknown command. `/help` dekho.")

# ══════════════════════════════════════════════
#                  🚀 LAUNCH
# ══════════════════════════════════════════════

if __name__ == "__main__":
    print("🌐 Flask server starting...")
    threading.Thread(target=run_web_server, daemon=True).start()

    print("📅 Scheduler engine starting...")
    threading.Thread(target=scheduler_engine, daemon=True).start()

    print("🔱 GOD NOVEL VIP BOT v4.0 — BAAP EDITION — LIVE!")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
