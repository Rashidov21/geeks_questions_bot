# Geeks Andijan IT Savol-Javob Boti

Telegram bot - IT savol-javob platformasi

## O'rnatish

### 1. Kerakli paketlarni o'rnatish:
```bash
pip install -r requirements.txt
```

### 2. Environment o'zgaruvchilarini sozlash:

`.env` fayl yaratish (tavsiya etiladi):

Loyiha papkasida `.env` fayl yarating va quyidagi ma'lumotlarni kiriting:

```env
TELEGRAM_BOT_TOKEN=your_bot_token
OPENAI_API_KEY=your_api_key
ADMIN_GROUP_ID=your_group_id
```

**Yoki environment o'zgaruvchilarini sozlash:**

**Windows (PowerShell):**
```powershell
$env:TELEGRAM_BOT_TOKEN="your_bot_token"
$env:OPENAI_API_KEY="your_api_key"
$env:ADMIN_GROUP_ID="your_group_id"
```

**Linux/Mac:**
```bash
export TELEGRAM_BOT_TOKEN="your_bot_token"
export OPENAI_API_KEY="your_api_key"
export ADMIN_GROUP_ID="your_group_id"
```

**Kerakli ma'lumotlar:**
- `TELEGRAM_BOT_TOKEN` - [@BotFather](https://t.me/BotFather) dan olingan bot token
- `OPENAI_API_KEY` - [OpenAI](https://platform.openai.com/) dan olingan API kaliti
- `ADMIN_GROUP_ID` - Admin guruh ID (guruhga @userinfobot ni qo'shib, uning ID sini oling)

### 3. Kurslarni bazaga yuklash (ixtiyoriy):
```bash
python init_courses.py
```

### 4. Botni ishga tushirish:
```bash
python bot.py
```

## Xususiyatlar

- ✅ Savol berish (telefon raqam bilan)
- ✅ ChatGPT integratsiyasi (yashirin, foydalanuvchiga ko'rinmaydi)
- ✅ Random delay (10-120 daqiqa) - javoblar "inson javob bergandek" vaqtda keladi
- ✅ Kurs tavsiyalari (savol mavzusiga mos)
- ✅ FAQ (eng ko'p savollar)
- ✅ Admin guruhga xabar yuborish (yangi savollar va kursga qiziqishlar)
- ✅ SQLite database (barcha ma'lumotlar saqlanadi)

## Bot ishlash prinsipi

1. Foydalanuvchi savol beradi
2. Savol bazaga yoziladi va admin guruhga yuboriladi
3. ChatGPT API dan javob olinadi (yashirincha)
4. Javob random vaqt (10-120 daqiqa) kechiktiriladi
5. Javob "Geeks Andijan mutaxassisi" nomidan yuboriladi
6. Javob oxirida mos kurs tavsiyasi beriladi

## Muhim eslatmalar

- ❌ Bot **synchronous** ishlaydi (async emas)
- ❌ AI borligi foydalanuvchiga **qat'iyan ko'rinmaydi**
- ✅ Javoblar "Geeks Andijan mutaxassisi" nomidan keladi
- ✅ Har bir javob oxirida kurs tavsiyasi beriladi
- ✅ "AI", "ChatGPT", "sun'iy intellekt" so'zlari qat'iyan taqiqlanadi

## Fayl struktura

```
geeks_questions_bot/
├── bot.py                 # Asosiy bot fayli
├── bot_handlers.py        # Bot handler funksiyalari
├── database.py            # Database modellari va funksiyalar
├── chatgpt_service.py     # ChatGPT integratsiyasi
├── config.py              # Sozlamalar
├── init_courses.py        # Kurslarni yuklash skripti
├── requirements.txt       # Python paketlari
├── README.md             # Hujjat
└── .env.example          # Environment o'zgaruvchilar misoli
```

## Admin funksiyalari

- Yangi savollar admin guruhga yuboriladi
- Kursga qiziqish bildirgan foydalanuvchilar haqida xabar keladi
- Barcha ma'lumotlar SQLite bazada saqlanadi

## Yordam

Savollar bo'lsa, loyiha muallifiga murojaat qiling.

