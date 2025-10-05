#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import asyncio
import aiohttp
import json
import os
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
import random
from aiogram.types import Message, FSInputFile
from deep_translator import GoogleTranslator

logging.basicConfig(level=logging.INFO)

from config import TOKEN

bot = Bot(token=TOKEN, timeout=30)
dp = Dispatcher()



@dp.message(CommandStart())
async def start(message: Message):
    menu_text = """
🤖 Добро пожаловать в мой бот!

📋 Доступные команды:
/start - Запустить бота
/help - Как пользоваться ботом  
/message - Отправить сообщение
/photo - Получить или отправить фотографию
/weather - Узнать погоду в случайном городе

🎤 Возможности:
• Отправь голосовое сообщение - я сохраню его
• Напиши любой текст - я переведу на английский
• Отправь фотографию - получу случайную реакцию

Просто выбери команду и я помогу тебе! 😊
    """
    await message.answer(menu_text)

@dp.message(Command('help'))
async def help_command(message: Message):
    help_text = """
📖 Как пользоваться ботом:

🔸 /start - Показать главное меню
🔸 /help - Показать эту справку
🔸 /message - Сообщение
🔸 /photo - Получить случайную фотографию
🔸 /weather - Узнать погоду в случайном городе

🎤 Дополнительные возможности:
• Отправь голосовое сообщение - сохраню в папку voice/
• Напиши любой текст - переведу на английский
• Отправь фотографию - дам случайную реакцию

Попробуй любую команду! 🚀
    """
    await message.answer(help_text)

@dp.message(Command('message'))
async def message_command(message: Message):
    await message.answer("Собака друг человека.")

@dp.message(Command('photo'))
async def photo_command(message: Message):
    photo_urls = [
        'https://i.pinimg.com/originals/97/dc/36/97dc361fe46afc4bc1845ce771614dc0.jpg',
        'https://i.pinimg.com/474x/8d/9e/d6/8d9ed6fa129b1763f2005dd8b6e61451.jpg',
        'https://picsum.photos/400/300'
    ]
    rand_photo = random.choice(photo_urls)
    await message.answer_photo(photo=rand_photo, caption='🖼️ Это супер крутая картинка!')

@dp.message(F.photo)
async def react_photo(message: Message):
    reactions = ['Ого, какая фотка! 📸', 'Непонятно, что это такое 🤔', 'Не отправляй мне такое больше 😅', 'Классное фото! 👍', 'Интересно! 🤩']
    rand_answer = random.choice(reactions)
    await message.answer(rand_answer)
    
    try:
        await bot.download(message.photo[-1], destination=f'img/{message.photo[-1].file_id}.jpg')
    except Exception as e:
        print(f"Ошибка при скачивании фото: {e}")

@dp.message(Command('weather'))
async def get_weather(message: Message):
    # Список городов для случайного выбора
    cities = [
        "Moscow", "London", "Paris", "Tokyo", "New York", "Berlin", "Rome", "Madrid",
        "Barcelona", "Amsterdam", "Vienna", "Prague", "Warsaw", "Stockholm",
        "Copenhagen", "Oslo", "Helsinki", "Dublin", "Edinburgh", "Zurich",
        "Geneva", "Brussels", "Budapest", "Bucharest", "Sofia", "Athens",
        "Istanbul", "Dubai", "Singapore", "Hong Kong", "Seoul", "Bangkok",
        "Sydney", "Melbourne", "Auckland", "Cape Town", "Cairo", "Marrakech"
    ]
    
    # Выбираем случайный город
    random_city = random.choice(cities)
    
    try:
        api_key = "4abc5223952ba5344de9d88eaf2fc6eb"
        url = f"https://api.openweathermap.org/data/2.5/weather?q={random_city}&appid={api_key}&units=metric"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    city_name = data['name']
                    country = data['sys']['country']
                    temp = data['main']['temp']
                    
                    weather_text = f"🌍 {city_name}, {country}\n🌡️ {temp}°C"
                    await message.answer(weather_text)
                elif response.status == 404:
                    await message.answer(f"❌ Город '{random_city}' не найден в базе данных")
                elif response.status == 401:
                    await message.answer("❌ Проблема с API ключом")
                else:
                    await message.answer(f"❌ Ошибка API: {response.status}")
                    
    except asyncio.TimeoutError:
        await message.answer("❌ Превышено время ожидания запроса")
    except aiohttp.ClientError as e:
        await message.answer(f"❌ Ошибка сети: {str(e)}")
    except Exception as e:
        await message.answer(f"❌ Неожиданная ошибка: {str(e)}")

@dp.message(F.voice)
async def save_voice(message: Message):
    try:
        os.makedirs('voice', exist_ok=True)
        file_name = f"voice_{message.voice.file_id}.ogg"
        await bot.download(message.voice, destination=f'voice/{file_name}')
        await message.answer(f"🎙 Голосовое сохранено как: {file_name}")
    except Exception as e:
        await message.answer(f"❌ Ошибка при сохранении: {e}")

@dp.message(F.text)
async def echo_message(message: Message):
    try:
        # Переводим текст на английский
        translation = GoogleTranslator(source='auto', target='en').translate(message.text)
        
        # Отправляем оригинал и перевод
        await message.answer(
            f"📝 Оригинал: '{message.text}'\n"
            f"🇺🇸 Перевод: '{translation}'"
        )
    except Exception as e:
        await message.answer(f"❌ Ошибка перевода: {e}")

async def main():
    try:
        print("Запускаю бота...")
        await dp.start_polling(bot)
    except Exception as e:
        print(f"Ошибка: {e}")
        print("Попробуй перезапустить бота через несколько секунд")

if __name__ == "__main__":
    asyncio.run(main())
