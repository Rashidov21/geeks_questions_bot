import os
from dotenv import load_dotenv

# .env faylni yuklash
load_dotenv()

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')

# OpenAI API Key
# Admin Group Chat ID (guruhga xabar yuborish uchun) - optional
ADMIN_GROUP_ID = os.getenv('ADMIN_GROUP_ID')

# Admin IDs (comma-separated) for sending questions as private messages to multiple admins
# Example: ADMIN_IDS=12345678,23456789
admin_ids_raw = os.getenv('ADMIN_IDS', '')
if admin_ids_raw:
	try:
		ADMIN_IDS = [int(x.strip()) for x in admin_ids_raw.split(',') if x.strip()]
	except Exception:
		ADMIN_IDS = []
else:
	ADMIN_IDS = []

# Database
DATABASE_NAME = 'geeks_bot.db'

# Bot nomi
BOT_NAME = "Geeks Andijan mutaxassisi"

