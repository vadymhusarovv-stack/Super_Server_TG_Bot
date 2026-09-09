import telebot
from telebot import types
import os
from mcstatus import JavaServer
from keep_alive import keep_alive

keep_alive()

TOKEN = os.environ.get('TELEGRAM_TOKEN')
bot = telebot.TeleBot(TOKEN)

SERVER_IP = "listing-dans.gl.joinmc.link"
SERVER_VERSION = "1.21.10"

def get_server_status():
    try:
        server = JavaServer.lookup(SERVER_IP)
        status = server.status()
        online_count = status.players.online
        max_players = status.players.max
        
        players_list = ""
        if status.players.sample:
            names = [p.name for p in status.players.sample]
            players_list = "\n👥 **Агенти в мережі:**\n" + "\n".join([f"• `{name}`" for name in names])
            
        return f"🟢 **СТАТУС: ONLINE**\n📊 **Гравці:** `{online_count}/{max_players}`{players_list}"
    except Exception:
        return "🔴 **СТАТУС: OFFLINE**\n⚠️ Зв'язок із сервером втрачено або він перезавантажується."

@bot.message_handler(commands=['start'])
def send_welcome(message):
    # Постійна зручна клавіатура внизу
    reply_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    reply_markup.add("🔌 IP Сервера", "👥 Онлайн Гравці")
    reply_markup.add("📜 Кастомні крафти", "🛡️ Стан Терміналу")

    welcome_text = (
        "⚙️ **Термінал Організації «Світ» активовано.**\n"
        "Оберіть потрібний протокол у меню нижче:"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=reply_markup, parse_mode="Markdown")

@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    text = message.text.lower()
    
    if "онлайн" in text or message.text == "👥 Онлайн Гравці":
        bot.send_message(message.chat.id, f"📡 **[СКАНУВАННЯ МЕРЕЖІ]:**\n\n{get_server_status()}", parse_mode="Markdown")
        
    elif "ip" in text or "айпі" in text or message.text == "🔌 IP Сервера":
        ip_text = (
            f"🎮 **Дані для підключення до сервера:**\n\n"
            f"📍 **IP:** `{SERVER_IP}` *(натисни, щоб скопіювати)*\n"
            f"⚙️ **Версія:** `{SERVER_VERSION}`"
        )
        bot.send_message(message.chat.id, ip_text, parse_mode="Markdown")
        
    elif "крафт" in text or "рецепт" in text or message.text == "📜 Кастомні крафти":
        bot.send_message(
            message.chat.id, 
            "⚙️ **База даних CustomRecipes:**\n\nУсі кастомні крафти доступні безпосередньо у грі через книгу рецептів (v1.21.10)!", 
            parse_mode="Markdown"
        )
        
    elif "стан" in text or message.text == "🛡️ Стан Терміналу":
        status_text = (
            "🛡️ **СТАТУС СИСТЕМ БЕЗПЕКИ:**\n\n"
            f"{get_server_status()}\n"
            "🟢 Модуль резервного копіювання: **АКТИВНИЙ**\n"
            "🔴 Склад Віталія: **⚠️ ЗАГРОЗА ПРОРИВУ**"
        )
        bot.send_message(message.chat.id, status_text, parse_mode="Markdown")
        
    elif "віталій" in text:
        bot.reply_to(message, "⚠️ ОБ'ЄКТ ПІД СУВОРИМ НАГЛЯДОМ. НЕ НАБЛИЖАЙТЕСЯ ДО СКЛАДУ.")
        
    else:
        bot.reply_to(message, f"Отримано невідому команду: {message.text}\n\n🤖 _Скористайся кнопками нижче або напиши «онлайн»_")

bot.infinity_polling()
