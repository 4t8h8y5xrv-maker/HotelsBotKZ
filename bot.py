import telebot
from telebot import types
from datetime import datetime
import requests

TOKEN = "8567376703:AAEiIFCs4HjdHL7NVT9vXwwe0T8uJRcvcFg"
RAPIDAPI = "0511c9edf7msh55d916f8a7229bbp1c4a86jsnd9750fc98c99"
RAPIDAPI_HOST = "booking-com15.p.rapidapi.com"

PHOTO_URL = "https://iel.ksu.edu.kz/images/page/ati/gb.jpg"

bot = telebot.TeleBot(TOKEN)
user_data = {}

TEXT = {
     "ru":{
          "welcome": "Привет 👋🏻 Я HotelBotKZ 🏨\n\nЯ помогу найти отели:\n⭐ по звездам\n💰 по цене\n📅 по датам",
          "choose_lang": "🌍 Выберите язык:",
          "search": "🔍 Поиск отелей",
          "enter_city": "🏙 *Введите город*\n✏️ Пример: Алматы",
          "enter_checkin": "📅 *Введите дату заезда*\nФормат: YYYY-MM-DD",
          "enter_checkout": "📅 *Введите дату выезда*\nФормат: YYYY-MM-DD",
          "choose_stars": "⭐ *Выберите звёздность отеля*",
          "enter_price": "💰 *Введите максимальную цену за ночь ($)*",
          "searching": "🔎 Ищем отели...",
          "not_found": "❌ Отели по заданным фильтрам не найдены, но вы можете посмотреть похожие варианты:",
          "new_search": "🔄 Новый поиск"
     },
     "en": {
        "welcome": "Hi 👋🏻 I'm *HotelBotKZ* 🏨\n\nI help you find hotels:\n⭐ by stars\n💰 by price\n📅 by dates",
        "choose_lang": "🌍 Choose language:",
        "search": "🔍 Search hotels",
        "enter_city": "🏙 *Enter city*\n✏️ Example: Almaty",
        "enter_checkin": "📅 *Enter check-in date*\nFormat: YYYY-MM-DD",
        "enter_checkout": "📅 *Enter check-out date*\nFormat: YYYY-MM-DD",
        "choose_stars": "⭐ *Choose hotel stars*",
        "enter_price": "💰 *Enter max price per night ($)*",
        "searching": "🔎 Searching hotels...",
        "not_found": "❌ No hotels found, but you can view similar options:",
        "new_search": "🔄 New search"
     }
}

@bot.message_handler(commands=["start"])
def start(message):
    user_data[message.chat.id] = {}

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🇷🇺 Руский", "🇺🇸 English")

    bot.send_photo(
        message.chat.id,
        photo=PHOTO_URL,
        caption="🌍 Выберите язык / Choose language"
    )

    bot.send_message(
         message.chat.id,
        "👇",
        reply_markup=markup
    )


@bot.message_handler(func=lambda message: message.text in ["🇷🇺 Руский", "🇺🇸 English"])
def set_language(message):
    lang = "ru" if "Руский" in message.text else "en"
    user_data[message.chat.id] = {"lang": lang}
    text = TEXT[lang]

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(text["search"])

    bot.send_photo(
        message.chat.id,
        PHOTO_URL,
        caption=text["welcome"],
        parse_mode="Markdown"
    )

    bot.send_message(
        message.chat.id,
        "👇",
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: message.text in["🔍 Поиск отелей", "🔍 Search hotels", "🔄 Новый поиск", "🔄 New search"])
def start_search(message):
    chat_id = message.chat.id
    lang = user_data[message.chat.id].get("lang", "ru")
    text = TEXT[lang]

    user_data[message.chat.id]["step"] = "city"
    bot.send_message(
        chat_id, 
        text["enter_city"],
        parse_mode="Markdown"
    )
    

@bot.message_handler(func=lambda message: message.chat.id in user_data and "step" in user_data[message.chat.id])
def steps_handler(message):
    chat_id = message.chat.id
    lang = user_data[chat_id].get("lang", "ru") 
    text = TEXT[lang]
    step = user_data[chat_id]["step"]

    if step == "city":
          user_data[chat_id]["city"] = message.text
          user_data[chat_id]["step"] = "checkin"
          bot.send_message(chat_id, text["enter_checkin"], parse_mode="Markdown")

    elif step == "checkin":
        try:
            datetime.strptime(message.text, "%Y-%m-%d")
            user_data[chat_id]["checkin"] = message.text
            user_data[chat_id]["step"] = "checkout"
            bot.send_message(message.chat_id, text["enter_checkout"], parse_mode="Markdown")
        except:
            bot.send_message(chat_id, "❌ YYYY-MM-DD")

    elif step == "checkout":
        try:
            datetime.strptime(message.text, "%Y-%m-%d")
            user_data[chat_id]["checkout"] = message.text
            user_data[chat_id]["step"] = "stars"

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
            markup.add("3 ⭐", "4 ⭐", "5 ⭐")
            bot.send_message(chat_id, text['choose_stars'], reply_markup=markup, parse_mode="Markdown")
        except:
            bot.send_message(chat_id, "❌ YYYY-MM-DD")

    elif step == "stars":
          user_data[chat_id]["stars"] = message.text[0]
          user_data[chat_id]["step"] = "price"
          bot.send_message(chat_id, text["enter_price"], parse_mode="Markdown")

    elif step == "price":
            if not message.text.isdigit():
                 bot.send_message(chat_id, "❌ Введите число" )
                 return
            user_data[chat_id]["price"] = message.text
            bot.send_message(chat_id, text["searching"])
            search_hotels(chat_id)


def search_hotels(chat_id):
    data = user_data[chat_id]
    lang = data.get("lang", "ru")
    text = TEXT[lang]

    url = "https://booking-com15.p.rapidapi.com/api/v1/hotels/searchHotels"
    headers = {
         "X-RapidAPI-Key": RAPIDAPI,
         "X-RapidAPI-Host": RAPIDAPI_HOST,
    }

    params = {
        "dest_type": "city",
        "query": data["city"],
        "arrival_date": data["checkin"],
        "departure_date": data["checkout"],
        "adults": 1,
        "room_qty": 1,
        "price_max": data["price"],
        "stars": data["stars"],
        "languagecode": lang
    }

    response = requests.get(url, headers=headers, params=params).json()
    hotels = response.get("data", {}).get("hotels", {})

    if not hotels:
         city = data["city"].replace(" ", "+")
         link = f"https://www.booking.com/searchresults.html?ss={city}"

         markup = types.InlineKeyboardMarkup()
         markup.add(types.InlineKeyboardButton("🔎 Booking.com", url=link))
         bot.send_message(chat_id, text["not_found"], reply_markup=markup)
    else:
     for hotel in hotels[:5]:
         prop = hotel["property"]
         price = prop.get('pticeBreakdown', {}).get('grossPrice', {}).get('value', 'N/A')
         info = f"🏨 {prop['name']}\n💰 ${price}"
         markup = types.ReplyKeyboardMarkup()
         markup.add(types.InlineKeyboardButton("🔑 Booking", url=prop['url']))
         bot.send_message(chat_id, info, reply_markup=markup)

    markup2 = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup2.add(text["new_search"])
    bot.send_message(chat_id, "👇", reply_markup=markup)


if __name__ == "__main__":
     bot.polling(non_stop=True)

         
        
