from telegram import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ConversationHandler
from database import Database
from config import ADMIN_GROUP_ID, BOT_NAME, ADMIN_IDS
from datetime import datetime

# Conversation states
PHONE, QUESTION = range(2)

class BotHandlers:
    def __init__(self, bot, db: Database):
        self.bot = bot
        self.db = db
        self.user_data = {}  # Foydalanuvchi ma'lumotlarini saqlash uchun
    
    def start(self, update, context):
        """/start command handler"""
        # Only respond to /start in private chats
        if update.effective_chat.type != 'private':
            return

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
            # Inline button qo'shamiz — adminlarga tez javob yozishni eslatadi
            keyboard = InlineKeyboardMarkup([[InlineKeyboardButton("📝 Javob berish", callback_data=f"reply_q:{question_id}")]])
            # If ADMIN_IDS configured, DM each admin privately; otherwise fallback to group
            if ADMIN_IDS:
                for admin_id in ADMIN_IDS:
                    try:
                        admin_msg = context.bot.send_message(chat_id=admin_id, text=admin_message, reply_markup=keyboard)
                        try:
                            self.db.add_admin_message_map(admin_id, admin_msg.message_id, question_id)
                        except Exception:
                            pass
                    except Exception as e:
                        print(f"Admin {admin_id} ga xabar yuborishda xato: {e}")
            else:
                admin_msg = self.bot.send_message(chat_id=ADMIN_GROUP_ID, text=admin_message, reply_markup=keyboard)
                try:
                    self.db.update_question_admin_message(question_id, admin_msg.message_id)
                except Exception:
                    pass
        except Exception as e:
            print(f"Admin guruhga xabar yuborishda xato: {e}")
        
        # Foydalanuvchiga javob
        update.message.reply_text(
            "Savolingiz mutaxassisga yuborildi. Javob tayyor bo'lgach, shu yerga yozamiz.",
            reply_markup=self.get_main_keyboard()
        )
        
        # Javob ChatGPT orqali olinmaydi — admin guruhiga yuborildi, admin javob beradi
        
        # User data ni tozalash
        if user_id in self.user_data:
            del self.user_data[user_id]
        
        return ConversationHandler.END
    
    def process_question_async(self, question_id: int, question_text: str, user_id: int):
        """Savolni background da qayta ishlash"""
        # Old ChatGPT processing removed. This method kept for compatibility but does nothing.
        return
    
    def send_answer_to_user(self, user_id: int, question: str, answer: str, course: str, question_id: int):
        """Foydalanuvchiga javob yuborish"""
        # This helper is no longer used; answers come from admin replies.
        return

    def admin_reply(self, update, context):
        """Admin guruhida reply qilingan xabarlarni userga qaytarish"""
        msg = update.message
        if not msg or not msg.reply_to_message:
            return

        admin_msg_id = msg.reply_to_message.message_id

        # Determine source: private admin DM (ADMIN_IDS) or admin group (ADMIN_GROUP_ID)
        q_row = None
        try:
            if msg.chat.type == 'private' and ADMIN_IDS and msg.chat.id in ADMIN_IDS:
                q_row = self.db.get_question_by_admin_map(msg.chat.id, admin_msg_id)
            elif ADMIN_GROUP_ID and msg.chat.id == int(ADMIN_GROUP_ID):
                q_row = self.db.get_question_by_admin_message(admin_msg_id)
        except Exception:
            q_row = None

        if not q_row:
            return

        # Table schema: id, telegram_user_id, username, phone_number, question_text, created_at, status, admin_message_id
            # Extract question_id and user_chat_id robustly
            if isinstance(q_row, dict):
                question_id = q_row.get('id')
                user_chat_id = q_row.get('telegram_user_id')
            else:
                # tuple: id, telegram_user_id, username, phone_number, question_text, created_at, status, admin_message_id
                try:
                    question_id = q_row[0]
                    user_chat_id = q_row[1]
                except Exception:
                    question_id = None
                    user_chat_id = None

            if not question_id or not user_chat_id:
                try:
                    msg.reply_text('Savol topilmadi yoki notoʻgʻri maʼlumot.');
                except:
                    pass
                return

            # Extract phone_number for fallback contact (if available)
            if isinstance(q_row, dict):
                phone_number = q_row.get('phone_number')
            else:
                try:
                    phone_number = q_row[3]
                except Exception:
                    phone_number = None

            # Ensure user_chat_id is int
            try:
                user_chat_id = int(user_chat_id)
            except Exception:
                try:
                    msg.reply_text('Foydalanuvchi ID notoʻgʻri formatda.')
                except:
                    pass
                return

            # Bazaga javobni yozish (agar matn bo'lsa saqlaymiz)
            answer_text = msg.text or ''
            try:
                if answer_text:
                    self.db.add_answer(question_id, answer_text)
            except Exception as e:
                print(f"DB add_answer xato: {e}")

            try:
                self.db.update_question_status(question_id, 'answered_by_admin')
            except Exception as e:
                print(f"DB update_question_status xato: {e}")

            # Try to deliver: use send_message for plain text, copy_message for media
            try:
                if msg.text and not (msg.photo or msg.document or msg.video or msg.audio or msg.voice or msg.sticker):
                    # Plain text — send_message may work even if user hasn't started bot? It will still fail if blocked.
                    context.bot.send_message(chat_id=user_chat_id, text=msg.text)
                else:
                    # For media or complex messages, copy the message to preserve content
                    context.bot.copy_message(chat_id=user_chat_id, from_chat_id=msg.chat.id, message_id=msg.message_id)

                try:
                    msg.reply_text('Javob foydalanuvchiga yuborildi.')
                except:
                    pass

                try:
                    self.db.mark_answer_sent(question_id)
                except Exception as e:
                    print(f"DB mark_answer_sent xato: {e}")
            except Exception as e:
                # Likely user hasn't started the bot or blocked it
                err_str = str(e)
                print(f"Foydalanuvchiga javob yuborishda xato: {err_str}")
                try:
                    # Give detailed feedback to admin for debugging
                    if '403' in err_str or 'forbidden' in err_str.lower():
                        msg.reply_text(f"Foydalanuvchiga yuborib bo'lmadi (403 Forbidden). Ehtimol foydalanuvchi botni boshlamagan yoki bloklagan. user_chat_id={user_chat_id}")
                    else:
                        msg.reply_text(f"Foydalanuvchiga yuborib bo'lmadi: {err_str}. user_chat_id={user_chat_id}")
                except:
                    pass

    def handle_reply_button(self, update, context):
        """CallbackQuery handler for 'Javob berish' inline button in admin group.
        It prompts the clicking admin to reply to the forwarded question message."""
        query = update.callback_query
        try:
            # Popup notification to the admin who clicked
            query.answer(text="Iltimos, savolga reply qilib javob yozing.")
        except Exception:
            pass
    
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
        if update.effective_chat.type != 'private':
            return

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

