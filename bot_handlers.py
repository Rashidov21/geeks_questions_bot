from telegram import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import ConversationHandler
from database import Database
from chatgpt_service import ChatGPTService
from config import ADMIN_GROUP_ID, BOT_NAME
import threading
import time
from datetime import datetime, timedelta

# Conversation states
PHONE, QUESTION = range(2)

class BotHandlers:
    def __init__(self, bot, db: Database, chatgpt: ChatGPTService):
        self.bot = bot
        self.db = db
        self.chatgpt = chatgpt
        self.user_data = {}  # Foydalanuvchi ma'lumotlarini saqlash uchun
    
    def start(self, update, context):
        """/start command handler"""
        welcome_text = """Assalomu alaykum!
Bu Geeks Andijan IT Savol-Javob boti.
IT bo'yicha savol qoldiring — mutaxassislarimiz javob beradi."""
        
        keyboard = [
            [KeyboardButton("📝 Savol berish")],
            [KeyboardButton("⭐ Eng ko'p savollar")],
            [KeyboardButton("🎓 Kurslarimiz")]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        update.message.reply_text(welcome_text, reply_markup=reply_markup)
    
    def ask_question(self, update, context):
        """Savol berish tugmasi"""
        update.message.reply_text(
            "Savolingizni qabul qilish uchun telefon raqamingizni yuboring:",
            reply_markup=ReplyKeyboardMarkup(
                [[KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)]],
                resize_keyboard=True,
                one_time_keyboard=True
            )
        )
        return PHONE
    
    def get_phone(self, update, context):
        """Telefon raqamni olish"""
        import re
        
        # Agar savol yuborilgan bo'lsa (PHONE state da)
        if update.message.text and not update.message.contact:
            text = update.message.text.strip()
            # Telefon raqam formatini tekshirish
            phone_pattern = r'^[\+]?[0-9\s\-\(\)]{9,15}$'
            if not re.match(phone_pattern, text):
                # Bu telefon raqam emas, ehtimol savol
                update.message.reply_text(
                    "❌ Avval telefon raqamingizni yuborishingiz kerak!\n\nIltimos, \"📱 Telefon raqamni yuborish\" tugmasini bosing yoki telefon raqamingizni raqamlar bilan yozing (masalan: +998901234567).",
                    reply_markup=ReplyKeyboardMarkup(
                        [[KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)]],
                        resize_keyboard=True,
                        one_time_keyboard=True
                    )
                )
                return PHONE  # PHONE state da qolish
        
        if update.message.contact:
            # Contact yuborilgan
            phone = update.message.contact.phone_number
        elif update.message.text:
            # Matn sifatida telefon raqam yuborilgan
            phone_text = update.message.text.strip()
            # Telefon raqam formatini tekshirish (raqamlar, +, -, bo'shliqlar)
            phone_pattern = r'^[\+]?[0-9\s\-\(\)]{9,15}$'
            if re.match(phone_pattern, phone_text):
                phone = phone_text
            else:
                # Noto'g'ri format
                update.message.reply_text(
                    "❌ Iltimos, telefon raqamingizni to'g'ri formatda yuboring yoki \"📱 Telefon raqamni yuborish\" tugmasini bosing.\n\nMisol: +998901234567 yoki 998901234567",
                    reply_markup=ReplyKeyboardMarkup(
                        [[KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)]],
                        resize_keyboard=True,
                        one_time_keyboard=True
                    )
                )
                return PHONE  # PHONE state da qolish
        else:
            # Hech narsa yuborilmagan
            update.message.reply_text(
                "❌ Iltimos, telefon raqamingizni yuboring:",
                reply_markup=ReplyKeyboardMarkup(
                    [[KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)]],
                    resize_keyboard=True,
                    one_time_keyboard=True
                )
            )
            return PHONE  # PHONE state da qolish
        
        # Telefon raqam to'g'ri yuborilgan
        self.user_data[update.effective_user.id] = {
            'phone': phone,
            'username': update.effective_user.username or update.effective_user.first_name
        }
        
        update.message.reply_text(
            "Rahmat! Endi savolingizni yozing:",
            reply_markup=ReplyKeyboardRemove()
        )
        return QUESTION
    
    def get_question(self, update, context):
        """Savolni olish va saqlash"""
        question_text = update.message.text
        user_id = update.effective_user.id
        user_info = self.user_data.get(user_id, {})
        
        # Telefon raqamni tekshirish
        if not user_info.get('phone'):
            update.message.reply_text(
                "❌ Avval telefon raqamingizni yuborishingiz kerak!\n\nIltimos, \"📝 Savol berish\" tugmasini bosing va telefon raqamingizni yuboring.",
                reply_markup=self.get_main_keyboard()
            )
            return ConversationHandler.END
        
        # Ma'lumotlarni bazaga yozish
        question_id = self.db.add_question(
            telegram_user_id=user_id,
            username=user_info.get('username', ''),
            phone_number=user_info.get('phone', ''),
            question_text=question_text
        )
        
        # Admin guruhga xabar yuborish
        admin_message = f"""🆕 Yangi savol:

👤 Foydalanuvchi: @{user_info.get('username', 'Noma\'lum')}
🆔 Telegram ID: {user_id}
📱 Telefon: {user_info.get('phone', 'Noma\'lum')}
❓ Savol: {question_text}
🆔 Savol ID: {question_id}
⏰ Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
        
        try:
            self.bot.send_message(chat_id=ADMIN_GROUP_ID, text=admin_message)
        except Exception as e:
            print(f"Admin guruhga xabar yuborishda xato: {e}")
        
        # Foydalanuvchiga javob
        update.message.reply_text(
            "Savolingiz mutaxassisga yuborildi. Javob tayyor bo'lgach, shu yerga yozamiz.",
            reply_markup=self.get_main_keyboard()
        )
        
        # ChatGPT dan javob olish va delay bilan yuborish
        self.process_question_async(question_id, question_text, user_id)
        
        # User data ni tozalash
        if user_id in self.user_data:
            del self.user_data[user_id]
        
        return ConversationHandler.END
    
    def process_question_async(self, question_id: int, question_text: str, user_id: int):
        """Savolni background da qayta ishlash"""
        def process():
            # ChatGPT dan javob olish
            answer_text, recommended_course, delay_minutes = self.chatgpt.generate_answer(question_text)
            
            # Bazaga javobni saqlash
            self.db.add_answer(question_id, answer_text, recommended_course, delay_minutes)
            
            # Delay vaqtini hisoblash
            delay_seconds = delay_minutes * 60
            
            # Kutilish
            time.sleep(delay_seconds)
            
            # Javobni yuborish
            self.send_answer_to_user(user_id, question_text, answer_text, recommended_course, question_id)
        
        # Background thread da ishlash
        thread = threading.Thread(target=process)
        thread.daemon = True
        thread.start()
    
    def send_answer_to_user(self, user_id: int, question: str, answer: str, course: str, question_id: int):
        """Foydalanuvchiga javob yuborish"""
        message = f"""👨‍💻 {BOT_NAME} javobi:

❓ Savol:
"{question}"

✅ Javob:
{answer}

🎓 Tavsiya:
Agar shu yo'nalishni chuqurroq o'rganmoqchi bo'lsangiz, 
bizning {course} kursimiz aynan mos keladi.

Agar xohlasangiz, bepul sinov darsiga yozib qo'yishimiz mumkin."""
        
        keyboard = [
            [KeyboardButton("🎓 Sinov darsiga yozilish")],
            [KeyboardButton("❓ Yana savol berish")]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        try:
            self.bot.send_message(
                chat_id=user_id,
                text=message,
                reply_markup=reply_markup
            )
            
            # Statusni yangilash
            self.db.update_question_status(question_id, 'answered')
            self.db.mark_answer_sent(question_id)
        except Exception as e:
            print(f"Javob yuborishda xato: {e}")
    
    def show_faq(self, update, context):
        """Eng ko'p savollar"""
        top_questions = self.db.get_top_questions(limit=10)
        
        if not top_questions:
            update.message.reply_text(
                "Hozircha savollar mavjud emas.",
                reply_markup=self.get_main_keyboard()
            )
            return
        
        faq_text = "⭐ Eng ko'p so'ralgan savollar:\n\n"
        
        for idx, item in enumerate(top_questions, 1):
            faq_text += f"{idx}. {item['question']}\n"
            faq_text += f"   👨‍💻 {BOT_NAME} javobi:\n"
            if item['answer']:
                # Javobni qisqartirish
                answer_preview = item['answer'][:150] + "..." if len(item['answer']) > 150 else item['answer']
                faq_text += f"   {answer_preview}\n"
            faq_text += "\n"
        
        update.message.reply_text(
            faq_text,
            reply_markup=self.get_main_keyboard()
        )
    
    def show_courses(self, update, context):
        """Kurslar ro'yxati"""
        courses_text = """🎓 Bizning kurslarimiz:

• Computer Science (3 oylik)
• Python FullStack dasturlash (14 oylik)
• Bolalar uchun dasturlash
• SMM
• Mobilografiya

Har bir kursda:
✅ Tajribali o'qituvchilar
✅ Amaliy loyihalar
✅ Karyera yordami
✅ Sertifikat

Bepul sinov darsiga yozilish uchun "📝 Savol berish" tugmasini bosing va savolingizni yuboring!"""
        
        update.message.reply_text(
            courses_text,
            reply_markup=self.get_main_keyboard()
        )
    
    def course_interest(self, update, context):
        """Sinov darsiga yozilish"""
        # Foydalanuvchi ma'lumotlarini olish
        user_id = update.effective_user.id
        username = update.effective_user.username or update.effective_user.first_name
        
        # Eng so'nggi javobdan kurs nomini olish
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.recommended_course, q.phone_number
            FROM answers a
            JOIN questions q ON a.question_id = q.id
            WHERE q.telegram_user_id = ?
            ORDER BY a.created_at DESC
            LIMIT 1
        ''', (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        course_name = result[0] if result and result[0] else "Computer Science"
        phone_number = result[1] if result and result[1] else "Noma'lum"
        
        # Kursga qiziqishni bazaga yozish
        if result:
            self.db.add_course_interest(user_id, phone_number, course_name)
        
        update.message.reply_text(
            "Rahmat! Tez orada siz bilan bog'lanamiz va sinov darsiga yozib qo'yamiz.",
            reply_markup=self.get_main_keyboard()
        )
        
        # Admin guruhga xabar
        admin_message = f"""🎓 Kursga qiziqish:

👤 Foydalanuvchi: @{username}
🆔 ID: {user_id}
📱 Telefon: {phone_number}
📚 Kurs: {course_name}
⏰ Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
        
        try:
            self.bot.send_message(chat_id=ADMIN_GROUP_ID, text=admin_message)
        except:
            pass
    
    def cancel(self, update, context):
        """Conversation bekor qilish"""
        update.message.reply_text(
            "Bekor qilindi.",
            reply_markup=self.get_main_keyboard()
        )
        return ConversationHandler.END
    
    def get_main_keyboard(self):
        """Asosiy klaviatura"""
        return ReplyKeyboardMarkup([
            [KeyboardButton("📝 Savol berish")],
            [KeyboardButton("⭐ Eng ko'p savollar")],
            [KeyboardButton("🎓 Kurslarimiz")]
        ], resize_keyboard=True)

