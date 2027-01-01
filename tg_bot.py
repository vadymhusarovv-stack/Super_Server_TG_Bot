import os
from datetime import datetime, timezone
import telebot
from telebot import types
from mcstatus import JavaServer
from keep_alive import keep_alive

keep_alive()

TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not TOKEN:
    raise RuntimeError("Не задано змінну оточення TELEGRAM_TOKEN")

bot = telebot.TeleBot(TOKEN)

SERVER_IP = "listing-dans.gl.joinmc.link"
SERVER_VERSION = "1.21.10"
ANNIVERSARY_DATE = "27.01.2027"

ANNIVERSARY_TEXT = (
    "🎉 **1 РІК СЕЗОНУ 3 — SUPER SERVER**\n\n"
    f"📅 Дата: `{ANNIVERSARY_DATE}`\n"
    "• Святкова сцена та брифінг\n"
    "• Колекційна Медалька Ветерана\n"
    "• Крос-платформний ARG-квест (архів `027`)\n"
    "• Фінальний шалкер у дусі оновленої економіки\n\n"
    "Заходь на сервер, перевіряй сайт та слідкуй за сигналами!"
)


def get_anniversary_countdown() -> str:
    now = datetime.now(timezone.utc).date()
    target = datetime.strptime(ANNIVERSARY_DATE, "%d.%m.%Y").date()
    days_left = (target - now).days

    if days_left > 0:
        return f"⏳ До події залишилось днів: **{days_left}**"
    if days_left == 0:
        return "🔥 **Сьогодні великий день — нам рівно 1 рік!**"
    return "✅ Річниця вже стартувала — шукай архів `027`!"


def get_server_status() -> str:
    try:
        server = JavaServer.lookup(SERVER_IP)
        status = server.status()
        online_count = status.players.online
        max_players = status.players.max

        players_list = ""
        if status.players.sample:
            names = [p.name for p in status.players.sample]
            players_list = "\n👥 **Агенти в мережі:**\n" + "\n".join(
                [f"• `{name}`" for name in names]
            )

        return (
            f"🟢 **СТАТУС: ONLINE**\n"
            f"📊 **Гравці:** `{online_count}/{max_players}`{players_list}"
        )
    except Exception:
        return (
            "🔴 **СТАТУС: OFFLINE**\n"
            "⚠️ Зв'язок із сервером втрачено або він перезавантажується."
        )


def send_anniversary(chat_id: int) -> None:
    text = f"{ANNIVERSARY_TEXT}\n\n{get_anniversary_countdown()}"
    bot.send_message(chat_id, text, parse_mode="Markdown")


@bot.message_handler(commands=["start"])
def send_welcome(message):
    inline_markup = types.InlineKeyboardMarkup(row_width=2)
    btn_site = types.InlineKeyboardButton(
        "🌐 Сайт (GitHub)",
        url="https://github.com/vadymhusarovv-stack/Super_Server_Site",
    )
    btn_ip = types.InlineKeyboardButton("🔌 Отримати IP", callback_data="get_ip")
    btn_recipes = types.InlineKeyboardButton(
        "📜 Кастомні крафти", callback_data="get_recipes"
    )
    btn_status = types.InlineKeyboardButton(
        "🛡️ Стан Терміналу", callback_data="system_status"
    )
    btn_anniv = types.InlineKeyboardButton(
        "🎉 Річниця 27.01", callback_data="anniversary_info"
    )

    inline_markup.add(btn_site)
    inline_markup.add(btn_ip, btn_recipes)
    inline_markup.add(btn_status, btn_anniv)

    reply_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    reply_markup.add("🔌 IP Сервера", "👥 Онлайн Гравці")
    reply_markup.add("📜 Кастомні крафти", "🛡️ Стан Терміналу")
    reply_markup.add("🎉 Річниця 27.01")

    welcome_text = (
        "⚙️ **Термінал Організації «Світ» активовано.**\n"
        "Введіть протокол доступу або скористайтеся швидкими кнопками нижче:"
    )

    bot.send_message(
        message.chat.id, welcome_text, reply_markup=inline_markup, parse_mode="Markdown"
    )
    bot.send_message(
        message.chat.id,
        "📱 _Панель швидкого доступу активовано._",
        reply_markup=reply_markup,
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["anniversary"])
def cmd_anniversary(message):
    send_anniversary(message.chat.id)


@bot.callback_query_handler(func=lambda call: True)
def callback_listener(call):
    if call.data == "get_ip":
        ip_text = (
            "🎮 **Дані для підключення:**\n\n"
            f"📍 **IP:** `{SERVER_IP}` *(натисни, щоб скопіювати)*\n"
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

    elif call.data == "anniversary_info":
        send_anniversary(call.message.chat.id)
        bot.answer_callback_query(call.id)


@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    text = message.text.lower()

    if "річниц" in text or "27" in text or "день народж" in text:
        send_anniversary(message.chat.id)

    elif "онлайн" in text or message.text == "👥 Онлайн Гравці":
        bot.send_message(
            message.chat.id,
            f"📡 **[СКАНУВАННЯ МЕРЕЖІ]:**\n\n{get_server_status()}",
            parse_mode="Markdown",
        )

    elif "ip" in text or "айпі" in text or message.text == "🔌 IP Сервера":
        ip_text = (
            "🎮 **Дані для підключення до сервера:**\n\n"
            f"📍 **IP:** `{SERVER_IP}` *(натисни, щоб скопіювати)*\n"
            f"⚙️ **Версія:** `{SERVER_VERSION}`"
        )
        bot.send_message(message.chat.id, ip_text, parse_mode="Markdown")

    elif "крафт" in text or "рецепт" in text or message.text == "📜 Кастомні крафти":
        bot.send_message(
            message.chat.id,
            "⚙️ **База даних CustomRecipes:**\n\nУсі кастомні крафти доступні безпосередньо у грі через книгу рецептів (v1.21.10)!",
            parse_mode="Markdown",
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
        bot.reply_to(
            message, "⚠️ ОБ'ЄКТ ПІД СУВОРИМ НАГЛЯДОМ. НЕ НАБЛИЖАЙТЕСЯ ДО СКЛАДУ."
        )

    else:
        bot.reply_to(
            message,
            f"Отримано невідому команду: {message.text}\n\n"
            "🤖 _Скористайся кнопками нижче або напиши «онлайн»_",
        )


bot.infinity_polling()
