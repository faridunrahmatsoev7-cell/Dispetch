import os
import random
import threading
import time
from flask import Flask, send_file
import telebot
from telebot import types

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0") or "0")
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://example.onrender.com/app")

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

users = {}

def get_user(uid):
    if uid not in users:
        users[uid] = {"money": 2800, "wins": 0, "last_bonus": 0}
    return users[uid]

def main_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(types.KeyboardButton("🎁 Ежедневный бонус"), types.KeyboardButton("🏁 Гонка"))
    kb.row(types.KeyboardButton("🎮 Открыть игру", web_app=types.WebAppInfo(url=WEBAPP_URL)))
    return kb

@bot.message_handler(commands=["start"])
def start(message):
    u = get_user(message.from_user.id)
    bot.send_message(
        message.chat.id,
        f"🚗 OTSECHKA TJ\n\nТвоя серая ВАЗ-2107 ждёт в гараже!\n💰 Баланс: {u['money']} сомони\n🏆 Побед: {u['wins']}\n\nНажимай 🎮 Открыть игру",
        reply_markup=main_keyboard()
    )

@bot.message_handler(func=lambda m: m.text == "🎁 Ежедневный бонус")
def bonus(message):
    u = get_user(message.from_user.id)
    now = time.time()
    if now - u["last_bonus"] < 86400:
        left = int((86400 - (now - u["last_bonus"])) / 3600)
        bot.send_message(message.chat.id, f"⏳ Бонус уже забран. Приходи через {left} ч.", reply_markup=main_keyboard())
    else:
        u["last_bonus"] = now
        u["money"] += 500
        bot.send_message(message.chat.id, f"🎁 +500 сомони!\n💰 Баланс: {u['money']}", reply_markup=main_keyboard())

@bot.message_handler(func=lambda m: m.text == "🏁 Гонка")
def race(message):
    u = get_user(message.from_user.id)
    my = random.randint(70, 130)
    enemy = random.randint(70, 130)
    if my > enemy:
        u["money"] += 400
        u["wins"] += 1
        text = f"🏁 ГОНКА\n\n🚗 Твоя 07: {my}\n🏎️ Соперник: {enemy}\n\n🏆 ПОБЕДА! +400 сомони\n💰 Баланс: {u['money']}"
    else:
        text = f"🏁 ГОНКА\n\n🚗 Твоя 07: {my}\n🏎️ Соперник: {enemy}\n\n❌ Проигрыш. Качай тачку в игре!"
    bot.send_message(message.chat.id, text, reply_markup=main_keyboard())

@app.route("/")
def home():
    return "OTSECHKA TJ BOT - Работает! 🚗"

@app.route("/app")
def webapp():
    return send_file("index.html")

def run_bot():
    while True:
        try:
            bot.infinity_polling(skip_pending=True)
        except Exception as e:
            print("Bot error:", e)
            time.sleep(5)

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
