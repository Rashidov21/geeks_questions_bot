import openai
import random
from config import OPENAI_API_KEY, MIN_DELAY_MINUTES, MAX_DELAY_MINUTES
from typing import Optional

class ChatGPTService:
    def __init__(self, db=None):
        openai.api_key = OPENAI_API_KEY
        self.db = db
    
    def generate_answer(self, question: str) -> tuple:
        """
        ChatGPT dan javob olish
        Returns: (answer_text, recommended_course, delay_minutes)
        """
        prompt = f"""Sen Geeks Andijan IT mutaxassisi sifatida javob ber.
Javob:
- inson yozgandek bo'lsin
- sodda va tushunarli bo'lsin
- AI yoki sun'iy intellekt haqida gapirma
- ohang do'stona va ekspertcha bo'lsin
- oxirida mos IT kursini tavsiya qil, majburlamasdan

Savol: {question}

Javobni faqat javob matnini yozing, boshqa izohlar qo'shmang."""

        try:
            # OpenAI API dan javob olish
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Sen Geeks Andijan IT mutaxassisi. Do'stona va professional javob ber. Hech qachon AI, ChatGPT yoki sun'iy intellekt haqida gapirma."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            answer_text = response.choices[0].message.content.strip()
            
            # AI haqidagi so'zlarni olib tashlash (agar bo'lsa)
            forbidden_words = ['AI', 'ChatGPT', 'sun\'iy intellekt', 'artificial intelligence', 'machine learning model', 'OpenAI']
            for word in forbidden_words:
                answer_text = answer_text.replace(word, '').replace(word.lower(), '').replace(word.upper(), '')
            
            # Kurs tavsiyasini ajratish
            if self.db:
                recommended_course = self.db.get_course_by_keywords(question + " " + answer_text)
            else:
                recommended_course = self._extract_course_recommendation(answer_text, question)
            
            # Random delay
            delay_minutes = random.randint(MIN_DELAY_MINUTES, MAX_DELAY_MINUTES)
            
            return answer_text, recommended_course, delay_minutes
            
        except Exception as e:
            print(f"ChatGPT xatosi: {e}")
            # Fallback javob
            return (
                "Savolingiz uchun rahmat! Bu mavzu bo'yicha mutaxassislarimiz tez orada batafsil javob beradi.",
                "Computer Science",
                random.randint(MIN_DELAY_MINUTES, MAX_DELAY_MINUTES)
            )
    
    def _extract_course_recommendation(self, answer_text: str, question: str) -> str:
        """Javobdan kurs nomini aniqlash (keyword matching)"""
        # Savol va javob matnini birlashtirib tekshirish
        combined_text = (question + " " + answer_text).lower()
        
        # Python FullStack
        if any(word in combined_text for word in ['python', 'django', 'flask', 'fullstack', 'full stack', 'backend', 'frontend', 'api', 'rest', 'web']):
            return "Python FullStack dasturlash"
        
        # Computer Science
        if any(word in combined_text for word in ['computer science', 'cs', 'algoritm', 'algorithm', 'data structure', 'structure', 'computer']):
            return "Computer Science"
        
        # Bolalar uchun dasturlash
        if any(word in combined_text for word in ['bolalar', 'kids', 'children', 'child', 'yosh', 'scratch', 'kids programming']):
            return "Bolalar uchun dasturlash"
        
        # SMM
        if any(word in combined_text for word in ['smm', 'social media', 'marketing', 'instagram', 'facebook', 'telegram', 'reklama']):
            return "SMM"
        
        # Mobilografiya
        if any(word in combined_text for word in ['mobilografiya', 'mobile photography', 'foto', 'photography', 'surat', 'video', 'camera', 'kamera']):
            return "Mobilografiya"
        
        # Default - Computer Science
        return "Computer Science"

