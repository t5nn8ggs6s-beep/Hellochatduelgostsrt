import telebot
import random
import time
from threading import Timer

# ========== НАСТРОЙКИ ==========
TOKEN = "8662439553:AAF7R5yl5N4-a0u6CRTD24UMAwaUU74w_yE"
bot = telebot.TeleBot(TOKEN)

ADMINS = [1541550837, 8289679178]  # сюда вписываем user_id админов
DUEL_INTERVAL = 3600  # Авто-дуэль каждые 1 час

# Хранилище участников и очков
participants = {}  # {user_id: username}
scores = {}        # {user_id: points}

# Примеры тем дуэлей
DUEL_TOPICS = [
    "Придумай лучший мем про кофе ☕",
    "Напиши смешную подпись к картинке",
    "Ответь на быстрый вопрос: 2+2*2=?",
    "Составь короткий стих из 4 слов",
    "Придумай смешной ник для кота"
]

# ========== ФУНКЦИИ ==========
def is_admin(user_id):
    return user_id in ADMINS

def choose_duelists():
    if len(participants) < 2:
        return None
    return random.sample(list(participants.items()), 2)

def start_duel(chat_id, duelists=None):
    if duelists is None:
        duelists = choose_duelists()
        if duelists is None:
            bot.send_message(chat_id, "⚠ Недостаточно участников для дуэли!")
            return
    user1_id, user1_name = duelists[0]
    user2_id, user2_name = duelists[1]

    topic = random.choice(DUEL_TOPICS)
    bot.send_message(chat_id, f"⚔ Дуэль! @{user1_name} против @{user2_name}!\nТема: {topic}\n🕒 У вас 5 минут на выполнение!")

    # Запускаем таймер для завершения дуэли
    Timer(300, end_duel, args=(chat_id, user1_id, user2_id)).start()

def end_duel(chat_id, user1_id, user2_id):
    # Случайный выбор победителя (можно заменить на логику оценки)
    winner_id = random.choice([user1_id, user2_id])
    scores[winner_id] = scores.get(winner_id, 0) + 1
    winner_name = participants[winner_id]
    bot.send_message(chat_id, f"🏆 Победитель дуэли: @{winner_name}!\nОчки: {scores[winner_id]}")

# Авто-дуэль по таймеру
def auto_duel(chat_id):
    start_duel(chat_id)
    Timer(DUEL_INTERVAL, auto_duel, args=(chat_id,)).start()

# ========== КОМАНДЫ ==========
@bot.message_handler(commands=['start'])
def cmd_start(message):
    participants[message.from_user.id] = message.from_user.username or message.from_user.first_name
    bot.reply_to(message, "Привет! Ты добавлен в список участников дуэлей.")

@bot.message_handler(commands=['duel'])
def cmd_duel(message):
    start_duel(message.chat.id)

@bot.message_handler(commands=['leaderboard'])
def cmd_leaderboard(message):
    if not scores:
        bot.send_message(message.chat.id, "Нет очков пока что!")
        return
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    text = "🏅 Топ участников:\n"
    for uid, pts in sorted_scores[:10]:
        uname = participants.get(uid, "Unknown")
        text += f"{uname}: {pts} очков\n"
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['mystats'])
def cmd_mystats(message):
    pts = scores.get(message.from_user.id, 0)
    bot.send_message(message.chat.id, f"@{message.from_user.username}: {pts} очков")

# ========== АДМИНСКИЕ КОМАНДЫ ==========
@bot.message_handler(commands=['add_duel'])
def cmd_add_duel(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "⚠ У вас нет прав для этой команды")
        return
    duelists = choose_duelists()
    if duelists:
        start_duel(message.chat.id, duelists)
    else:
        bot.send_message(message.chat.id, "Недостаточно участников для дуэли!")

@bot.message_handler(commands=['reset_points'])
def cmd_reset_points(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "⚠ У вас нет прав для этой команды")
        return
    global scores
    scores = {}
    bot.send_message(message.chat.id, "✅ Все очки сброшены!")

@bot.message_handler(commands=['broadcast'])
def cmd_broadcast(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "⚠ У вас нет прав для этой команды")
        return
    text = message.text.replace("/broadcast", "", 1).strip()
    if not text:
        bot.reply_to(message, "Введите текст для рассылки!")
        return
    for uid in participants.keys():
        bot.send_message(uid, f"📢 Админ рассылка: {text}")

# ========== СТАРТ БОТА ==========
# Чтобы авто-дуэль запускалась, нужно вызвать auto_duel(chat_id) для нужного чата
# auto_duel(CHAT_ID)

print("🤖 Бот запущен!")
bot.infinity_polling()
