import os
import random
import threading
from flask import Flask, send_file
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

# === ТОКЕН И АДМИН - ТОЛЬКО ИЗ RENDER! ===
# В Render -> Environment должно быть:
# BOT_TOKEN = токен от @BotFather
# ADMIN_ID = твой ID из @userinfobot
# WEBAPP_URL = https://твой-сервис.onrender.com/app

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://otsechka-tj-bot.onrender.com/app")

if not TOKEN:
    print("ОШИБКА: Нет токена! Добавь BOT_TOKEN в Render -> Environment")
    raise SystemExit

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# === СТАТИКА ДЛЯ MINI APP ===
@app.route('/')
def home():
    return "OTSECHKA TJ BOT - Работает! 🚗"

@app.route('/app')
def webapp():
    return send_file('index.html')

# === БАЗА ИГРОКОВ (пока в памяти) ===
users = {}

# === ДЕТАЛИ КАК В ОТСЕЧКЕ - РАЗБОР ПО ЧАСТЯМ ===
# Только ВАЗ-2107, первая версия бесплатная
PARTS = {
    "engine": {"name": "🔩 Двигатель / ГБЦ", "items": [
        {"name": "ГБЦ Сток", "price": 0, "hp": 0, "torque": 0},
        {"name": "ГБЦ Пиленая", "price": 2500, "hp": 6, "torque": 5},
        {"name": "ГБЦ + Распредвал", "price": 6000, "hp": 12, "torque": 8},
    ]},
    "fuel": {"name": "⛽ Топливная система", "items": [
        {"name": "Карбюратор Сток", "price": 0, "hp": 0, "torque": 0},
        {"name": "Карбюратор Солекс", "price": 1800, "hp": 4, "torque": 2},
        {"name": "Январь - 4 Дросселя", "price": 5000, "hp": 10, "torque": -10},
    ]},
    "ecu": {"name": "🧠 ЭБУ / Отсечка", "items": [
        {"name": "ЭБУ Сток", "price": 0, "hp": 0, "torque": 0},
        {"name": "Январь 7.2", "price": 2200, "hp": 5, "torque": 4},
        {"name": "Январь 7.2 + Отсечка 7000", "price": 4000, "hp": 8, "torque": 6},
    ]},
    "exhaust": {"name": "💨 Выхлоп", "items": [
        {"name": "Выхлоп Сток", "price": 0, "hp": 0, "torque": 0},
        {"name": "Прямоток", "price": 1500, "hp": 4, "torque": 3},
        {"name": "Прямоток + Паук 4-2-1", "price": 3500, "hp": 7, "torque": 5},
    ]},
    "transmission": {"name": "⚙️ Трансмиссия", "items": [
        {"name": "Главная пара 3.9", "price": 0, "hp": 0, "torque": 0},
        {"name": "Главная пара 4.3", "price": 2000, "hp": 3, "torque": 10},
        {"name": "КПП Спорт + Пара 4.3", "price": 4500, "hp": 5, "torque": 15},
    ]},
    "suspension": {"name": "🛞 Подвеска", "items": [
        {"name": "Подвеска Сток", "price": 0, "hp": 0, "torque": 0},
        {"name": "Занижение -50", "price": 1800, "hp": 2, "torque": 2},
        {"name": "Пневма", "price": 5000, "hp": 3, "torque": 3},
    ]},
}

def get_user(user_id):
    if user_id not in users:
        users[user_id] = {
            "money": 5000,
            "car": "ВАЗ-2107",
            "parts": {"engine": 0, "fuel": 0, "ecu": 0, "exhaust": 0, "transmission": 0, "suspension": 0},
            "wins": 0,
            "username": "Без ника"
        }
    return users[user_id]

def calc_stats(user):
    hp, tq = 75.8, 116
    for cat, idx in user["parts"].items():
        item = PARTS[cat]["items"][idx]
        hp += item["hp"]
        tq += item["torque"]
    return round(hp, 1), tq

def is_admin(user_id):
    return user_id == ADMIN_ID

def main_menu(user_id):
    kb = InlineKeyboardMarkup()
    # КНОПКА ОТКРЫТЬ - КАК НА ТВОЕМ СКРИНШОТЕ
    kb.add(InlineKeyboardButton("🚗 ОТКРЫТЬ ИГРУ", web_app=WebAppInfo(url=WEBAPP_URL)))
    kb.add(InlineKeyboardButton("🚗 Гараж (в чате)", callback_data="garage"))
    kb.add(InlineKeyboardButton("🔧 Тюнинг по частям", callback_data="tuning"))
    kb.add(InlineKeyboardButton("🏁 Гонка (+деньги)", callback_data="race"))
    kb.add(InlineKeyboardButton("💰 Ежедневный бонус", callback_data="bonus"))
    if is_admin(user_id):
        kb.add(InlineKeyboardButton("👑 Админ-панель", callback_data="admin"))
    return kb

@bot.message_handler(commands=['start'])
def start(message):
    u = get_user(message.chat.id)
    u["username"] = f"@{message.from_user.username}" if message.from_user.username else message.from_user.first_name
    hp, tq = calc_stats(u)
    bot.send_message(message.chat.id,
        f"🔥 *ОТСЕЧКА TJ* 🔥\n\n"
        f"Добро пожаловать в гараж, бро!\n\n"
        f"🚗 Твоя машина: {u['car']}\n"
        f"💪 Мощность: {hp} л.с.\n"
        f"🔥 Момент: {tq} Нм\n"
        f"💰 Деньги: {u['money']} сомони\n\n"
        f"Качай свою 07-ку по частям, как в Отсечке!\n"
        f"Нажми *ОТКРЫТЬ ИГРУ* 👇",
        reply_markup=main_menu(message.chat.id), parse_mode="Markdown")

# === АДМИН КОМАНДЫ ===
@bot.message_handler(commands=['admin'])
def admin_cmd(message):
    if not is_admin(message.chat.id):
        bot.send_message(message.chat.id, "⛔ Ты не админ!")
        return
    show_admin(message.chat.id, None)

def show_admin(chat_id, msg_id=None):
    total_players = len(users)
    total_money = sum(u["money"] for u in users.values())
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("💸 Выдать бонус игроку", callback_data="admin_give_list"))
    kb.add(InlineKeyboardButton("🎁 Всем по +5000", callback_data="admin_give_all"))
    kb.add(InlineKeyboardButton("📊 Список игроков", callback_data="admin_list"))
    kb.add(InlineKeyboardButton("⬅️ Назад", callback_data="garage"))
    text = f"👑 *АДМИН-ПАНЕЛЬ*\n\nИгроков: {total_players}\nВсего денег в игре: {total_money} сомони\n\nВыбери действие:"
    if msg_id:
        bot.edit_message_text(text, chat_id, msg_id, reply_markup=kb, parse_mode="Markdown")
    else:
        bot.send_message(chat_id, text, reply_markup=kb, parse_mode="Markdown")

@bot.message_handler(commands=['give'])
def give_cmd(message):
    # Использование: /give 123456789 5000
    if not is_admin(message.chat.id):
        return
    try:
        parts = message.text.split()
        target_id = int(parts[1])
        amount = int(parts[2])
        target = get_user(target_id)
        target["money"] += amount
        bot.send_message(message.chat.id, f"✅ Выдал {amount} сомони игроку {target_id}\nТеперь у него: {target['money']}")
        try:
            bot.send_message(target_id, f"🎁 Админ выдал тебе бонус: +{amount} сомони!\nТеперь у тебя: {target['money']} сомони")
        except:
            pass
    except:
        bot.send_message(message.chat.id, "Использование: /give ID_ИГРОКА СУММА\nПример: /give 123456789 5000")

@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    u = get_user(call.message.chat.id)
    hp, tq = calc_stats(u)
    uid = call.message.chat.id

    if call.data == "garage":
        text = f"🚗 *ГАРАЖ*\n\nМашина: {u['car']}\nМощность: {hp} л.с.\nМомент: {tq} Нм\nДеньги: {u['money']} сомони\nПобед: {u['wins']}\n\n*Установлено:*\n"
        for cat, idx in u["parts"].items():
            text += f"• {PARTS[cat]['name']}: {PARTS[cat]['items'][idx]['name']}\n"
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=main_menu(uid), parse_mode="Markdown")

    elif call.data == "tuning":
        kb = InlineKeyboardMarkup()
        for cat, data in PARTS.items():
            cur = data["items"][u["parts"][cat]]["name"]
            kb.add(InlineKeyboardButton(f"{data['name']} | Сейчас: {cur}", callback_data=f"cat_{cat}"))
        kb.add(InlineKeyboardButton("⬅️ Назад", callback_data="garage"))
        bot.edit_message_text("🔧 *ТЮНИНГ ПО ЧАСТЯМ*\nВыбери категорию:", call.message.chat.id, call.message.message_id, reply_markup=kb, parse_mode="Markdown")

    elif call.data.startswith("cat_"):
        cat = call.data.replace("cat_", "")
        kb = InlineKeyboardMarkup()
        for i, item in enumerate(PARTS[cat]["items"]):
            owned = "✅" if u["parts"][cat] == i else ""
            kb.add(InlineKeyboardButton(f"{item['name']} | {item['price']} сом | +{item['hp']} л.с. {owned}", callback_data=f"buy_{cat}_{i}"))
        kb.add(InlineKeyboardButton("⬅️ Назад", callback_data="tuning"))
        bot.edit_message_text(f"{PARTS[cat]['name']}\nВыбери деталь:", call.message.chat.id, call.message.message_id, reply_markup=kb)

    elif call.data.startswith("buy_"):
        _, cat, idx = call.data.split("_")
        idx = int(idx)
        item = PARTS[cat]["items"][idx]
        if u["parts"][cat] == idx:
            bot.answer_callback_query(call.id, "Уже установлено!")
            return
        if u["money"] < item["price"]:
            bot.answer_callback_query(call.id, f"Не хватает! Нужно {item['price']} сомони")
            return
        old_price = PARTS[cat]["items"][u["parts"][cat]]["price"]
        u["money"] = u["money"] - item["price"] + old_price // 2
        u["parts"][cat] = idx
        hp2, tq2 = calc_stats(u)
        bot.answer_callback_query(call.id, f"Установлено: {item['name']}! Теперь {hp2} л.с.")
        bot.edit_message_text(f"✅ Установлено: {item['name']}\n\nТеперь у тебя {hp2} л.с. / {tq2} Нм\nДеньги: {u['money']} сомони", call.message.chat.id, call.message.message_id, reply_markup=main_menu(uid))

    elif call.data == "race":
        enemy_hp = random.randint(70, 130)
        enemy_name = random.choice(["ВАЗ-2106", "ВАЗ-2101", "Приора", "ВАЗ-2114"])
        if hp > enemy_hp:
            win = random.randint(800, 1500)
            u["money"] += win
            u["wins"] += 1
            text = f"🏁 *ПОБЕДА!*\n\nТы ({hp} л.с.) vs {enemy_name} ({enemy_hp} л.с.)\n+{win} сомони\nДеньги: {u['money']}"
        else:
            lose = 300
            u["money"] = max(0, u["money"] - lose)
            text = f"💥 *ПОРАЖЕНИЕ*\n\nТы ({hp} л.с.) vs {enemy_name} ({enemy_hp} л.с.)\n-{lose} сомони\nКачай тачку в тюнинге!"
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=main_menu(uid), parse_mode="Markdown")

    elif call.data == "bonus":
        u["money"] += 1000
        bot.answer_callback_query(call.id, "+1000 сомони! Заходи каждый день")
        bot.edit_message_text(f"💰 Бонус получен! +1000 сомони\nТеперь: {u['money']} сомони", call.message.chat.id, call.message.message_id, reply_markup=main_menu(uid))

    # === АДМИН КНОПКИ ===
    elif call.data == "admin":
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "Ты не админ!")
            return
        show_admin(uid, call.message.message_id)

    elif call.data == "admin_list":
        if not is_admin(uid):
            return
        text = "📊 *СПИСОК ИГРОКОВ*\n\n"
        for pid, pu in list(users.items())[:20]:
            php, _ = calc_stats(pu)
            text += f"ID: `{pid}` | {pu.get('username','?')} | {php} л.с. | {pu['money']} сом\n"
        text += "\nЧтобы выдать бонус: /give ID СУММА"
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("⬅️ Назад в админку", callback_data="admin"))
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=kb, parse_mode="Markdown")

    elif call.data == "admin_give_list":
        if not is_admin(uid):
            return
        kb = InlineKeyboardMarkup()
        for pid, pu in list(users.items())[:10]:
            kb.add(InlineKeyboardButton(f"{pu.get('username','?')} | {pu['money']} сом", callback_data=f"admin_give_{pid}"))
        kb.add(InlineKeyboardButton("⬅️ Назад", callback_data="admin"))
        bot.edit_message_text("💸 Выбери кому выдать бонус:", call.message.chat.id, call.message.message_id, reply_markup=kb)

    elif call.data.startswith("admin_give_"):
        if not is_admin(uid):
            return
        target_id = int(call.data.replace("admin_give_", ""))
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("+1000 сомони", callback_data=f"do_give_{target_id}_1000"))
        kb.add(InlineKeyboardButton("+5000 сомони", callback_data=f"do_give_{target_id}_5000"))
        kb.add(InlineKeyboardButton("+20000 сомони", callback_data=f"do_give_{target_id}_20000"))
        kb.add(InlineKeyboardButton("+100000 сомони", callback_data=f"do_give_{target_id}_100000"))
        kb.add(InlineKeyboardButton("⬅️ Назад", callback_data="admin"))
        bot.edit_message_text(f"Кому: {target_id}\nСколько выдать?", call.message.chat.id, call.message.message_id, reply_markup=kb)

    elif call.data.startswith("do_give_"):
        if not is_admin(uid):
            return
        _, _, target_id, amount = call.data.split("_")
        target_id = int(target_id)
        amount = int(amount)
        target = get_user(target_id)
        target["money"] += amount
        bot.answer_callback_query(call.id, f"Выдал +{amount}!")
        bot.edit_message_text(f"✅ Выдал +{amount} сомони игроку {target_id}\nТеперь у него: {target['money']}", call.message.chat.id, call.message.message_id, reply_markup=main_menu(uid))
        try:
            bot.send_message(target_id, f"🎁 Админ выдал тебе бонус: +{amount} сомони!\nТеперь у тебя: {target['money']} сомони 💰")
        except:
            pass

    elif call.data == "admin_give_all":
        if not is_admin(uid):
            return
        for pu in users.values():
            pu["money"] += 5000
        bot.answer_callback_query(call.id, "Всем выдано по 5000!")
        bot.edit_message_text("✅ Всем игрокам выдано по +5000 сомони!", call.message.chat.id, call.message.message_id, reply_markup=main_menu(uid))

def run_bot():
    print("Бот запущен...")
    bot.infinity_polling()

def run_app():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_bot).start()
    run_app()
