import telebot
import random
import re
import time
import datetime
import requests
import json

TOKEN = "8782247014:AAENLQf7rJhEBNKdJz-oNJkYm9N5tnBTqBQ"  # BotFather dan token qo'ying
bot = telebot.TeleBot(TOKEN)

# ================ MA'LUMOTLAR BAZASI ================

# O'zbekcha javoblar
responses = {
    "salom": ["Assalomu alaykum! 😊", "Salom! Xush kelibsiz! 🤗", "Hey! Qalay? 🌟"],
    "qalay": ["Rahmat, yaxshi! Sizchi? 😊", "A'lo! Yordam kerakmi? 👍", "Zo'r! Savolingiz bormi? 💡"],
    "raxmat": ["Marhamat! 🤝", "Arzimaydi! 😊", "Doim yordamga tayyorman! 💪"],
    "xayr": ["Xayr! Yana keling! 👋", "Salomat bo'ling! 🌟", "Ko'rishguncha! 😊"]
}

# Topishmoqlar
riddles = [
    {"q": "Nima bir ko'zli, lekin ko'rmaydi?", "j": "igna"},
    {"q": "Qor yog'ayotgan edi, bir quyon keldi. Uning tagida nima bor?", "j": "qor"},
    {"q": "Bir tuxum qaynatilsa 5 daqiqa, 10 ta tuxum qancha vaqtda qaynatiladi?", "j": "5"},
    {"q": "Dunyoda eng baland nima?", "j": "tog'"},
    {"q": "Qo'lingda ushlab bo'lmaydigan narsa nima?", "j": "tutun"},
    {"q": "Nima 100 marta aytilsa, yana 100 marta aytiladi?", "j": "savol"},
    {"q": "Suvda yurib, ho'l bo'lmaydigan nima?", "j": "quyosh"},
]

# Lug'at
uzbek_words = {
    "olma": "🍎 Olma - meva. Ranglari qizil, yashil, sariq bo'ladi. Sog'liq uchun juda foydali!",
    "non": "🍞 Non - eng muhim oziq-ovqat. O'zbeklarda non juda qadrlanadi. ",
    "suv": "💧 Suv - hayot manbai. Kuniga 2 litr suv ichish tavsiya etiladi.",
    "kitob": "📚 Kitob - bilim manbai. Har kuni kitob o'qish foydali!",
    "maktab": "🏫 Maktab - o'quvchilar bilim oladigan joy.",
    "o'qituvchi": "👩‍🏫 O'qituvchi - bilim beradigan inson. Ularni hurmat qilish kerak.",
    "do'st": "👫 Do'st - qiyin paytda yordam beradigan inson.",
    "uy": "🏠 Uy - odam yashaydigan joy. Uyingiz obod bo'lsin!",
    "ish": "💼 Ish - pul topish manbai. Ishni sevib qiling!",
    "oilam": "👨‍👩‍👧‍👦 Oila - eng qadrli boylik. Oilangizni asrang!"
}

# Eslatmalar saqlash
reminders = {}

# Statistikalar
user_stats = {}

# ================ KALKULYATOR ================
def calculate(text):
    # Qo'shish
    if '+' in text and not '/' in text and not '*' in text:
        numbers = re.findall(r'\d+', text)
        if len(numbers) >= 2:
            result = sum(int(n) for n in numbers[:2])
            return f"🧮 {numbers[0]} + {numbers[1]} = {result} ✅"

    # Ayirish
    if '-' in text and text.count('-') == 1:
        numbers = re.findall(r'\d+', text)
        if len(numbers) >= 2:
            result = int(numbers[0]) - int(numbers[1])
            return f"🧮 {numbers[0]} - {numbers[1]} = {result} ✅"

    # Ko'paytirish
    if '*' in text or '×' in text:
        numbers = re.findall(r'\d+', text)
        if len(numbers) >= 2:
            result = int(numbers[0]) * int(numbers[1])
            return f"🧮 {numbers[0]} × {numbers[1]} = {result} ✅"

    # Bo'lish
    if '/' in text or '÷' in text:
        numbers = re.findall(r'\d+', text)
        if len(numbers) >= 2 and int(numbers[1]) != 0:
            result = int(numbers[0]) / int(numbers[1])
            return f"🧮 {numbers[0]} ÷ {numbers[1]} = {result:.2f} ✅"

    return None

# ================ OB-HAVO (sinov uchun) ================
def get_weather(city="Tashkent"):
    # Bu sinov uchun oddiy ma'lumot (real API kerak bo'lsa, OpenWeatherMap dan key olish kerak)
    weather_data = {
        "toshkent": "☀️ Toshkentda havo: 25°C, Quyoshli",
        "samarqand": "🌤️ Samarqandda havo: 23°C, Ochiq",
        "buxoro": "☀️ Buxoroda havo: 28°C, Issiq",
        "namangan": "🌧️ Namanganda havo: 20°C, Yomg'irli",
    }
    city_lower = city.lower()
    for key in weather_data:
        if key in city_lower:
            return weather_data[key]
    return f"🌍 {city.capitalize()} shahri uchun ob-havo ma'lumoti topilmadi. Hozircha Toshkent, Samarqand, Buxoro, Namangan shaharlari bor."

# ================ VALYUTA KURSI (sinov) ================
def get_currency():
    # Sinov uchun oddiy ma'lumot
    return """
💵 *VALYUTA KURSLARI* (Markaziy bank ma'lumoti)

🇺🇸 USD - 12,700 so'm
🇪🇺 EUR - 13,800 so'm
🇷🇺 RUB - 140 so'm
🇬🇧 GBP - 16,200 so'm

📅 Sana: {}""".format(datetime.datetime.now().strftime("%d.%m.%Y"))

# ================ BOT BUYRUQLARI ================

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    if user_id not in user_stats:
        user_stats[user_id] = {"messages": 0, "games": 0}

    bot.reply_to(message, """
🤖 *O'ZBEK AI BOT v2.0*

Assalomu alaykum! Men sizga yordam beradigan botman.

📚 *BUYRUQLAR RO'YXATI:*

📝 *Asosiy buyruqlar:*
/salom - Salomlashish
/yordam - Yordam olish
/profile - Mening profilim

🎮 *O'yinlar:*
/topishmoq - Topishmoq olish
/javob [javob] - Topishmoqqa javob berish
/random - Tasodifiy son
/oyna - Tanga tashlash

📖 *Ma'lumot:*
/lugat [so'z] - So'z ma'nosi (olma, non, kitob...)
/obhavo [shahar] - Ob-havo ma'lumoti
/valyuta - Valyuta kurslari
/vaqt - Hozirgi vaqt

⏰ *Eslatmalar:*
/eslatma [matn] - Eslatma qo'yish
/myeslatmalar - Mening eslatmalarim

🎁 *Bonus:*
/kupon - Kunlik bonus

💡 *Matematik misollar:* 5+5, 10-3, 4×6, 20÷4

✍️ *Istalgan savolingizni yozing!*
""", parse_mode='Markdown')

@bot.message_handler(commands=['yordam'])
def help_command(message):
    bot.reply_to(message, """
📖 *YORDAM* - Barcha buyruqlar:

✅ /salom - Salom aytadi
✅ /topishmoq - Topishmoq beradi
✅ /javob [matn] - Topishmoqqa javob
✅ /lugat [so'z] - So'z ma'nosi
✅ /obhavo [shahar] - Ob-havo
✅ /valyuta - Dollar kursi
✅ /vaqt - Hozirgi vaqt
✅ /eslatma [matn] - Eslatma
✅ /myeslatmalar - Eslatmalar ro'yxati
✅ /random [1-100] - Tasodifiy son
✅ /oyna - Tanga tashlash
✅ /kupon - Kunlik bonus
✅ /profile - Statistika
✅ /clear - Suhbatni tozalash

📝 *Matematika:* 5+5, 10-3, 4*6, 20/4
""", parse_mode='Markdown')

@bot.message_handler(commands=['salom'])
def say_hello(message):
    user_name = message.from_user.first_name
    bot.reply_to(message, f"{random.choice(responses['salom'])} {user_name}!")

@bot.message_handler(commands=['vaqt'])
def show_time(message):
    now = datetime.datetime.now()
    time_text = now.strftime("⏰ %H:%M:%S")
    date_text = now.strftime("📅 %d-%m-%Y")
    bot.reply_to(message, f"{time_text}\n{date_text}")

@bot.message_handler(commands=['random'])
def random_number(message):
    try:
        parts = message.text.split()
        if len(parts) > 1:
            max_num = int(parts[1])
            num = random.randint(1, max_num)
        else:
            num = random.randint(1, 100)
        bot.reply_to(message, f"🎲 Tasodifiy son: **{num}**", parse_mode='Markdown')
    except:
        bot.reply_to(message, "❌ /random 50 - 1 dan 50 gacha son chiqaradi")

@bot.message_handler(commands=['oyna'])
def flip_coin(message):
    result = random.choice(["🪙 Orqa", "🪙 Old"])
    bot.reply_to(message, f"{result}!")

@bot.message_handler(commands=['topishmoq'])
def send_riddle(message):
    riddle = random.choice(riddles)
    user_riddle[message.chat.id] = riddle
    bot.reply_to(message, f"❓ *Topishmoq:*\n\n{riddle['q']}\n\n💡 Javob: /javob [javobingiz]", parse_mode='Markdown')

@bot.message_handler(commands=['javob'])
def check_riddle(message):
    chat_id = message.chat.id
    if chat_id not in user_riddle:
        bot.reply_to(message, "❌ Avval /topishmoq bering!")
        return

    answer = message.text.replace('/javob', '').strip().lower()
    correct = user_riddle[chat_id]['j'].lower()

    if answer == correct:
        bot.reply_to(message, f"✅ *To'g'ri!* 🎉\nJavob: {correct}", parse_mode='Markdown')
        if chat_id in user_stats:
            user_stats[chat_id]["games"] += 1
    else:
        bot.reply_to(message, f"❌ *Xato!* 😔\nTo'g'ri javob: {correct}", parse_mode='Markdown')

    del user_riddle[chat_id]

@bot.message_handler(commands=['lugat'])
def dictionary(message):
    try:
        word = message.text.replace('/lugat', '').strip().lower()
        if word in uzbek_words:
            bot.reply_to(message, f"📖 *{word.capitalize()}:*\n{uzbek_words[word]}", parse_mode='Markdown')
        else:
            words_list = ', '.join(list(uzbek_words.keys())[:10])
            bot.reply_to(message, f"❌ '{word}' so'zi lug'atda yo'q.\n📚 Mavjud so'zlar: {words_list}")
    except:
        bot.reply_to(message, "❌ /lugat olma - so'z ma'nosini bilish")

@bot.message_handler(commands=['obhavo'])
def weather(message):
    try:
        city = message.text.replace('/obhavo', '').strip()
        if not city:
            city = "Toshkent"
        result = get_weather(city)
        bot.reply_to(message, result)
    except:
        bot.reply_to(message, "❌ /obhavo Toshkent")

@bot.message_handler(commands=['valyuta'])
def currency(message):
    bot.reply_to(message, get_currency(), parse_mode='Markdown')

@bot.message_handler(commands=['eslatma'])
def set_reminder(message):
    try:
        reminder_text = message.text.replace('/eslatma', '').strip()
        if not reminder_text:
            bot.reply_to(message, "❌ /eslatma 18:00 Uyga kelish")
            return

        chat_id = message.chat.id
        if chat_id not in reminders:
            reminders[chat_id] = []

        reminders[chat_id].append({
            "text": reminder_text,
            "time": datetime.datetime.now().strftime("%H:%M %d.%m")
        })
        bot.reply_to(message, f"✅ Eslatma qo'shildi:\n📝 {reminder_text}")
    except:
        bot.reply_to(message, "❌ Xato yuz berdi")

@bot.message_handler(commands=['myeslatmalar'])
def my_reminders(message):
    chat_id = message.chat.id
    if chat_id in reminders and reminders[chat_id]:
        text = "📋 *Sizning eslatmalaringiz:*\n\n"
        for i, r in enumerate(reminders[chat_id][-5:], 1):
            text += f"{i}. {r['text']} ({r['time']})\n"
        bot.reply_to(message, text, parse_mode='Markdown')
    else:
        bot.reply_to(message, "📭 Sizda hozircha eslatmalar yo'q.\n/eslatma matn qo'shing")

@bot.message_handler(commands=['kupon'])
def daily_bonus(message):
    chat_id = message.chat.id
    today = datetime.datetime.now().strftime("%Y%m%d")

    if chat_id in user_stats and user_stats[chat_id].get("last_bonus") == today:
        bot.reply_to(message, "❌ Bugungi bonusni allaqachon olgansiz! Ertaga kelishingiz mumkin.")
        return

    points = random.randint(10, 50)
    if chat_id not in user_stats:
        user_stats[chat_id] = {"messages": 0, "games": 0, "bonus": 0}

    user_stats[chat_id]["bonus"] = user_stats[chat_id].get("bonus", 0) + points
    user_stats[chat_id]["last_bonus"] = today

    bot.reply_to(message, f"🎁 *KUNLIK BONUS!*\n\nSiz {points} ball oldingiz! 🎉\nJami ball: {user_stats[chat_id]['bonus']}", parse_mode='Markdown')

@bot.message_handler(commands=['profile'])
def profile(message):
    chat_id = message.chat.id
    if chat_id not in user_stats:
        user_stats[chat_id] = {"messages": 0, "games": 0, "bonus": 0}

    stats = user_stats[chat_id]
    level = "🟤 Yangi" if stats.get("bonus", 0) < 100 else "⚪ Tajribali" if stats.get("bonus", 0) < 300 else "🟢 Usta"

    text = f"""
👤 *PROFILINGIZ*

Ism: {message.from_user.first_name}
📊 Daraja: {level}
🎮 O'yinlar: {stats.get('games', 0)}
💎 Bonus ball: {stats.get('bonus', 0)}
💬 Xabarlar: {stats.get('messages', 0)}
"""
    bot.reply_to(message, text, parse_mode='Markdown')

@bot.message_handler(commands=['clear'])
def clear_chat(message):
    chat_id = message.chat.id
    if chat_id in reminders:
        reminders[chat_id] = []
    bot.reply_to(message, "🗑️ Barcha ma'lumotlar tozalandi!")

# ================ TOPISHMOQLAR UCHUN ================
user_riddle = {}

# ================ ASOSIY XABARLARGA JAVOB ================
@bot.message_handler(func=lambda message: True)
def reply_all(message):
    text = message.text.lower()
    user_id = message.chat.id

    # Statistikani yangilash
    if user_id not in user_stats:
        user_stats[user_id] = {"messages": 0, "games": 0, "bonus": 0}
    user_stats[user_id]["messages"] = user_stats[user_id].get("messages", 0) + 1

    # Matematik hisoblash
    math_result = calculate(text)
    if math_result:
        bot.reply_to(message, math_result)
        return

    # Salomlashish
    if any(word in text for word in ['salom', 'assalom', 'alaykum', 'hello', 'hi']):
        bot.reply_to(message, random.choice(responses["salom"]))
    elif any(word in text for word in ['qalay', 'yaxshimisiz', 'ahvol']):
        bot.reply_to(message, random.choice(responses["qalay"]))
    elif any(word in text for word in ['rahmat', 'tashakkur', 'thanks']):
        bot.reply_to(message, random.choice(responses["raxmat"]))
    elif any(word in text for word in ['xayr', 'bay', 'bye']):
        bot.reply_to(message, random.choice(responses["xayr"]))
    elif "isming nima" in text:
        bot.reply_to(message, "Mening ismim 'O'zbek AI Bot'! 🤖")
    elif "yordam" in text:
        bot.reply_to(message, "/yordam yozing, barcha buyruqlarni ko'rasiz!")
    else:
        bot.reply_to(message, f"🤔 {message.from_user.first_name}, tushunmadim.\n/yordam yozing!")

# ================ BOTNI ISHGA TUSHIRISH ================
print("🚀 O'ZBEK AI BOT ishga tushdi!")
print("=" * 40)
print("✅ /salom - Salomlashish")
print("✅ /topishmoq - Topishmoq olish")
print("✅ /lugat - So'z ma'nosi")
print("✅ /obhavo - Ob-havo")
print("✅ /valyuta - Valyuta kursi")
print("✅ /vaqt - Hozirgi vaqt")
print("✅ /eslatma - Eslatma qo'shish")
print("✅ /random - Tasodifiy son")
print("✅ /oyna - Tanga tashlash")
print("✅ /kupon - Kunlik bonus")
print("✅ /profile - Statistika")
print("=" * 40)
print("Bot ishlayapti...")
print("To'xtatish uchun Ctrl+C bosing")

bot.infinity_polling()
