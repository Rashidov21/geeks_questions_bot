import os
from dotenv import load_dotenv

# .env faylni yuklash
load_dotenv()

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')

# OpenAI API Key
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'YOUR_OPENAI_API_KEY_HERE')

# Admin Group Chat ID (guruhga xabar yuborish uchun)
ADMIN_GROUP_ID = os.getenv('ADMIN_GROUP_ID', 'YOUR_ADMIN_GROUP_ID_HERE')

# Database
DATABASE_NAME = 'geeks_bot.db'

# Delay settings (daqiqalarda)
MIN_DELAY_MINUTES = 1
MAX_DELAY_MINUTES = 5

# Bot nomi
BOT_NAME = "Geeks Andijan mutaxassisi"

