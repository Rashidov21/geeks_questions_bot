import sqlite3
import datetime
from typing import Optional, List, Dict

class Database:
    def __init__(self, db_name: str):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Questions jadvali
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_user_id INTEGER NOT NULL,
                username TEXT,
                phone_number TEXT NOT NULL,
                question_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'pending'
            )
        ''')
        
        # Answers jadvali
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                answer_text TEXT NOT NULL,
                recommended_course TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                delay_minutes INTEGER,
                sent_at TIMESTAMP,
                FOREIGN KEY (question_id) REFERENCES questions(id)
            )
        ''')
        
        # Courses jadvali (kurs mapping uchun)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_name TEXT NOT NULL UNIQUE,
                course_description TEXT,
                keywords TEXT
            )
        ''')
        
        # Course interest tracking (user kursga qiziqish bildirganda)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS course_interests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_user_id INTEGER NOT NULL,
                phone_number TEXT NOT NULL,
                course_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_question(self, telegram_user_id: int, username: str, phone_number: str, question_text: str) -> int:
        """Savolni bazaga qo'shish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO questions (telegram_user_id, username, phone_number, question_text)
            VALUES (?, ?, ?, ?)
        ''', (telegram_user_id, username or 'Noma\'lum', phone_number, question_text))
        question_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return question_id
    
    def get_question(self, question_id: int) -> Optional[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM questions WHERE id = ?', (question_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'telegram_user_id': row[1],
                'username': row[2],
                'phone_number': row[3],
                'question_text': row[4],
                'created_at': row[5],
                'status': row[6]
            }
        return None
    
    def add_answer(self, question_id: int, answer_text: str, recommended_course: str, delay_minutes: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO answers (question_id, answer_text, recommended_course, delay_minutes)
            VALUES (?, ?, ?, ?)
        ''', (question_id, answer_text, recommended_course, delay_minutes))
        conn.commit()
        conn.close()
    
    def update_question_status(self, question_id: int, status: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE questions SET status = ? WHERE id = ?', (status, question_id))
        conn.commit()
        conn.close()
    
    def mark_answer_sent(self, question_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE answers 
            SET sent_at = CURRENT_TIMESTAMP 
            WHERE question_id = ?
        ''', (question_id,))
        conn.commit()
        conn.close()
    
    def get_pending_answers(self) -> List[Dict]:
        """Delay vaqti o'tgan, lekin hali yuborilmagan javoblarni olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.id, a.question_id, a.answer_text, a.recommended_course, 
                   a.delay_minutes, q.created_at, q.telegram_user_id
            FROM answers a
            JOIN questions q ON a.question_id = q.id
            WHERE a.sent_at IS NULL
            AND datetime(q.created_at, '+' || a.delay_minutes || ' minutes') <= datetime('now')
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'question_id': row[1],
            'answer_text': row[2],
            'recommended_course': row[3],
            'delay_minutes': row[4],
            'question_created_at': row[5],
            'telegram_user_id': row[6]
        } for row in rows]
    
    def get_top_questions(self, limit: int = 10) -> List[Dict]:
        """Eng ko'p so'ralgan savollar (FAQ)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT question_text, COUNT(*) as count, 
                   (SELECT answer_text FROM answers WHERE question_id = questions.id LIMIT 1) as answer_text,
                   (SELECT recommended_course FROM answers WHERE question_id = questions.id LIMIT 1) as recommended_course
            FROM questions
            WHERE status = 'answered'
            GROUP BY question_text
            ORDER BY count DESC
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'question': row[0],
            'count': row[1],
            'answer': row[2],
            'course': row[3]
        } for row in rows]
    
    def add_course(self, course_name: str, course_description: str = None, keywords: str = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR IGNORE INTO courses (course_name, course_description, keywords)
            VALUES (?, ?, ?)
        ''', (course_name, course_description, keywords))
        conn.commit()
        conn.close()
    
    def get_course_by_keywords(self, text: str) -> Optional[str]:
        """Matndan kurs nomini topish (keyword matching)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT course_name, keywords FROM courses')
        courses = cursor.fetchall()
        conn.close()
        
        text_lower = text.lower()
        for course_name, keywords in courses:
            if keywords:
                keyword_list = [k.strip().lower() for k in keywords.split(',')]
                if any(keyword in text_lower for keyword in keyword_list):
                    return course_name
        
        # Agar mos kelmasa, default kurs
        return "Computer Science"
    
    def add_course_interest(self, telegram_user_id: int, phone_number: str, course_name: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO course_interests (telegram_user_id, phone_number, course_name)
            VALUES (?, ?, ?)
        ''', (telegram_user_id, phone_number, course_name))
        conn.commit()
        conn.close()

