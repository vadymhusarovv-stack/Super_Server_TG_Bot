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
    inline_markup = types.InlineKeyboardMarkup(row_width=2)
    btn_site = types.InlineKeyboardButton("🌐 Сайт (GitHub)", url="https://github.com/vadymhusarovv-stack/Super_Server_Site")
    btn_ip = types.InlineKeyboardButton("🔌 Отримати IP", callback_data="get_ip")
    btn_recipes = types.InlineKeyboardButton("📜 Кастомні крафти", callback_data="get_recipes")
    btn_status = types.InlineKeyboardButton("🛡️ Стан Терміналу", callback_data="system_status")
    
    inline_markup.add(btn_site)
    inline_markup.add(btn_ip, btn_recipes)
    inline_markup.add(btn_status)

    reply_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    reply_markup.add("🔌 IP Сервера", "👥 Онлайн Гравці")
    reply_markup.add("📜 Кастомні крафти", "🛡️ Стан Терміналу")

    welcome_text = (
        "⚙️ **Термінал Організації «Світ» активовано.**\n"
        "Введіть протокол доступу або скористайтеся швидкими кнопками нижче:"
    )
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=inline_markup, parse_mode="Markdown")
    bot.send_message(message.chat.id, "📱 _Панель швидкого доступу активовано._", reply_markup=reply_markup, parse_mode="Markdown")


@bot.callback_query_handler(func=lambda call: True)
def callback_listener(call):
    if call.data == "get_ip":
        ip_text = (
            f"🎮 **Дані для підключення:**\n\n"
            f"📍 **IP:** `{SERVER_IP}` *(клацни для копіювання)*\n"
            f"⚙️ **Версія:** `{SERVER_VERSION}`"
        )
        bot.send_message(call.message.chat.id, ip_text, parse_mode="Markdown")
        bot.answer_callback_query(call.id) 
        
    elif call.data == "get_recipes":
        recipes_text = (
            "📜 **База даних CustomRecipes:**\n\n"
            "Усі кастомні крафти доступні безпосередньо у грі через книгу рецептів (v1.21.10)!"
        )
        bot.send_message(call.message.chat.id, recipes_text, parse_mode="Markdown")
        bot.answer_callback_query(call.id)
        
    elif call.data == "system_status":
        status_text = (
            "🛡️ **СТАТУС СИСТЕМ БЕЗПЕКИ:**\n\n"
            f"{get_server_status()}\n"
            "🟢 Модуль резервного копіювання: **АКТИВНИЙ**\n"
            "🔴 Склад Віталія: **⚠️ ЗАГРОЗА ПРОРИВУ**"
        )
        bot.send_message(call.message.chat.id, status_text, parse_mode="Markdown")
        bot.answer_callback_query(call.id)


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
