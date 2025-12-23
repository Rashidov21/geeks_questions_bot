"""
Kurslarni bazaga yuklash skripti
Ishga tushirish: python init_courses.py
"""
from database import Database

def init_courses():
    db = Database('geeks_bot.db')
    
    courses = [
        {
            'name': 'Computer Science',
            'description': 'Computer Science - 3 oylik kurs',
            'keywords': 'computer science, cs, programming, dasturlash, algoritm, data structure, structure'
        },
        {
            'name': 'Python FullStack dasturlash',
            'description': 'Python FullStack dasturlash - 14 oylik kurs',
            'keywords': 'python, fullstack, full stack, django, flask, backend, frontend, api, rest, web development, full stack development'
        },
        {
            'name': 'Bolalar uchun dasturlash',
            'description': 'Bolalar uchun dasturlash kursi',
            'keywords': 'bolalar, kids, children, child, yosh, dasturlash, programming, scratch, bolalar uchun, kids programming'
        },
        {
            'name': 'SMM',
            'description': 'Social Media Marketing kursi',
            'keywords': 'smm, social media, marketing, instagram, facebook, telegram, marketing, reklama, social media marketing'
        },
        {
            'name': 'Mobilografiya',
            'description': 'Mobilografiya kursi',
            'keywords': 'mobilografiya, mobile photography, foto, photography, surat, video, mobile, telefon, camera, kamera'
        }
    ]
    
    for course in courses:
        db.add_course(
            course['name'],
            course['description'],
            course['keywords']
        )
        print(f"✅ {course['name']} qo'shildi")
    
    print("\n🎉 Barcha kurslar muvaffaqiyatli yuklandi!")

if __name__ == '__main__':
    init_courses()

