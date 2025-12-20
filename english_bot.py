import asyncio
import json
from datetime import datetime
from telegram import Bot
from telegram.error import TelegramError
import schedule
import time
import google.generativeai as genai
import os

# Configuration
BOT_TOKEN = os.environ.get('8528264035:AAEMRZzaHrR71QD3g3avjlPBOHoQp9eXAUs')
CHANNEL_ID = os.environ.get('@EnglishVocabulary30Quiz')
GEMINI_API_KEY = os.environ.get('AIzaSyBrEcWoIiCOotmt7RxkX4ZSKDa0_bmUCa8')

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

def create_question_message(question_num, level, question_data):
    """Create formatted question message"""
    level_names = {
        'beginner': '🟢 Beginner',
        'intermediate': '🟡 Intermediate',
        'advanced': '🔴 Advanced'
    }
    
    message = f"📚 Question #{question_num} - Level: {level_names[level]}\n\n"
    message += f"❓ {question_data['question']}\n\n"
    
    for i, option in enumerate(question_data['options']):
        message += f"{chr(65+i)}) {option}\n"
    
    return message

def create_answer_message(question_data):
    """Create answer message"""
    correct_option = chr(65 + question_data['answer'])
    correct_text = question_data['options'][question_data['answer']]
    return f"✅ Correct Answer: {correct_option}) {correct_text}"

async def generate_questions_with_gemini():
    """Generate questions using Gemini API"""
    
    prompt = """Generate 30 English vocabulary quiz questions as follows:
- 10 beginner level questions (simple everyday words like: happy, book, table)
- 10 intermediate level questions (medium difficulty words like: accomplish, generous, maintain)
- 10 advanced level questions (advanced words like: ephemeral, pragmatic, eloquent)

Each question should include:
1. English word
2. Question asking "What does [word] mean?"
3. Four options (one correct, three plausible but incorrect)
4. Correct answer index (0 to 3)

Return ONLY pure JSON without any explanation or markdown formatting:
{
  "beginner": [
    {"word": "happy", "question": "What does 'happy' mean?", "options": ["Joyful", "Sad", "Angry", "Tired"], "answer": 0},
    ...
  ],
  "intermediate": [...],
  "advanced": [...]
}

Return only JSON, no ```json tags, no explanations."""

    try:
        response = model.generate_content(prompt)
        content = response.text.strip()
        
        # Clean output
        if content.startswith('```json'):
            content = content[7:]
        elif content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        
        questions = json.loads(content)
        print("✓ New questions received from Gemini")
        return questions
        
    except json.JSONDecodeError as e:
        print(f"✗ JSON parsing error: {e}")
        print(f"Received content: {content[:200]}...")
        return None
    except Exception as e:
        print(f"✗ Error generating questions: {e}")
        return None

# Backup questions (in case of API error)
BACKUP_QUESTIONS = {
    'beginner': [
        {'word': 'cat', 'question': 'What does "cat" mean?', 'options': ['A small furry pet animal', 'A large wild animal', 'A bird', 'A fish'], 'answer': 0},
        {'word': 'book', 'question': 'What does "book" mean?', 'options': ['A set of written pages', 'A computer', 'A phone', 'A table'], 'answer': 0},
        {'word': 'happy', 'question': 'What does "happy" mean?', 'options': ['Feeling joy', 'Feeling sad', 'Feeling angry', 'Feeling tired'], 'answer': 0},
        {'word': 'water', 'question': 'What does "water" mean?', 'options': ['Clear liquid we drink', 'Food', 'Air', 'Soil'], 'answer': 0},
        {'word': 'house', 'question': 'What does "house" mean?', 'options': ['A building where people live', 'A school', 'A park', 'A street'], 'answer': 0},
        {'word': 'friend', 'question': 'What does "friend" mean?', 'options': ['A person you know well', 'An enemy', 'A stranger', 'An acquaintance'], 'answer': 0},
        {'word': 'big', 'question': 'What does "big" mean?', 'options': ['Large in size', 'Small', 'Medium', 'Thin'], 'answer': 0},
        {'word': 'good', 'question': 'What does "good" mean?', 'options': ['Of high quality', 'Bad', 'Average', 'Excellent'], 'answer': 0},
        {'word': 'love', 'question': 'What does "love" mean?', 'options': ['Strong affection', 'Hate', 'Fear', 'Joy'], 'answer': 0},
        {'word': 'eat', 'question': 'What does "eat" mean?', 'options': ['Consume food', 'Drink', 'Sleep', 'Run'], 'answer': 0}
    ],
    'intermediate': [
        {'word': 'accomplish', 'question': 'What does "accomplish" mean?', 'options': ['To complete successfully', 'To start', 'To stop', 'To forget'], 'answer': 0},
        {'word': 'generous', 'question': 'What does "generous" mean?', 'options': ['Willing to give', 'Stingy', 'Fearful', 'Brave'], 'answer': 0},
        {'word': 'maintain', 'question': 'What does "maintain" mean?', 'options': ['To keep in good condition', 'To destroy', 'To buy', 'To sell'], 'answer': 0},
        {'word': 'benefit', 'question': 'What does "benefit" mean?', 'options': ['An advantage or profit', 'A loss', 'A cost', 'A salary'], 'answer': 0},
        {'word': 'significant', 'question': 'What does "significant" mean?', 'options': ['Important or notable', 'Insignificant', 'Simple', 'Complex'], 'answer': 0},
        {'word': 'consider', 'question': 'What does "consider" mean?', 'options': ['To think about carefully', 'To ignore', 'To forget', 'To reject'], 'answer': 0},
        {'word': 'organize', 'question': 'What does "organize" mean?', 'options': ['To arrange systematically', 'To mess up', 'To hide', 'To display'], 'answer': 0},
        {'word': 'require', 'question': 'What does "require" mean?', 'options': ['To need or demand', 'To suggest', 'To reject', 'To accept'], 'answer': 0},
        {'word': 'adequate', 'question': 'What does "adequate" mean?', 'options': ['Sufficient or enough', 'Insufficient', 'Too much', 'Too little'], 'answer': 0},
        {'word': 'enhance', 'question': 'What does "enhance" mean?', 'options': ['To improve or increase', 'To damage', 'To copy', 'To delete'], 'answer': 0}
    ],
    'advanced': [
        {'word': 'ephemeral', 'question': 'What does "ephemeral" mean?', 'options': ['Lasting for a short time', 'Eternal', 'Powerful', 'Weak'], 'answer': 0},
        {'word': 'pragmatic', 'question': 'What does "pragmatic" mean?', 'options': ['Practical and realistic', 'Idealistic', 'Emotional', 'Imaginative'], 'answer': 0},
        {'word': 'eloquent', 'question': 'What does "eloquent" mean?', 'options': ['Fluent and persuasive', 'Stuttering', 'Silent', 'Talkative'], 'answer': 0},
        {'word': 'meticulous', 'question': 'What does "meticulous" mean?', 'options': ['Very careful and precise', 'Careless', 'Hasty', 'Slow'], 'answer': 0},
        {'word': 'ubiquitous', 'question': 'What does "ubiquitous" mean?', 'options': ['Present everywhere', 'Rare', 'Scarce', 'Unique'], 'answer': 0},
        {'word': 'inevitable', 'question': 'What does "inevitable" mean?', 'options': ['Certain to happen', 'Preventable', 'Optional', 'Possible'], 'answer': 0},
        {'word': 'ambiguous', 'question': 'What does "ambiguous" mean?', 'options': ['Unclear or vague', 'Clear', 'Obvious', 'Specific'], 'answer': 0},
        {'word': 'tenacious', 'question': 'What does "tenacious" mean?', 'options': ['Persistent and determined', 'Giving up easily', 'Indifferent', 'Uninterested'], 'answer': 0},
        {'word': 'pristine', 'question': 'What does "pristine" mean?', 'options': ['In original perfect condition', 'Polluted', 'Damaged', 'Old'], 'answer': 0},
        {'word': 'benevolent', 'question': 'What does "benevolent" mean?', 'options': ['Kind and generous', 'Malicious', 'Selfish', 'Indifferent'], 'answer': 0}
    ]
}

async def send_daily_questions():
    """Send daily questions to channel"""
    bot = Bot(token=BOT_TOKEN)
    
    try:
        # Generate new questions
        print("🔄 Generating new questions with Gemini...")
        questions = await asyncio.to_thread(generate_questions_with_gemini)
        
        # Use backup questions if API fails
        if not questions:
            print("⚠️ Using backup questions")
            questions = BACKUP_QUESTIONS
        
        question_num = 1
        
        # Send daily header
        header = f"📅 Today's Questions - {datetime.now().strftime('%Y/%m/%d')}\n"
        header += "━━━━━━━━━━━━━━━━━━━━━\n"
        header += "🎯 30 English Vocabulary Quiz Questions\n"
        header += "🟢 Beginner | 🟡 Intermediate | 🔴 Advanced"
        await bot.send_message(chat_id=CHANNEL_ID, text=header)
        await asyncio.sleep(2)
        
        # Send 10 questions from each level
        for level in ['beginner', 'intermediate', 'advanced']:
            selected_questions = questions[level][:10]
            
            for question_data in selected_questions:
                # Send question
                question_msg = create_question_message(question_num, level, question_data)
                await bot.send_message(chat_id=CHANNEL_ID, text=question_msg)
                await asyncio.sleep(1)
                
                # Send answer
                answer_msg = create_answer_message(question_data)
                await bot.send_message(chat_id=CHANNEL_ID, text=answer_msg)
                await asyncio.sleep(2)
                
                question_num += 1
        
        # Send footer
        footer = "━━━━━━━━━━━━━━━━━━━━━\n"
        footer += "✨ Today's practice is complete!\n"
        footer += "📖 See you tomorrow with new questions.\n"
        footer += "💬 Good luck!"
        await bot.send_message(chat_id=CHANNEL_ID, text=footer)
        
        print(f"✓ Questions for {datetime.now().strftime('%Y/%m/%d')} sent successfully")
        
    except TelegramError as e:
        print(f"✗ Telegram error: {e}")
    except Exception as e:
        print(f"✗ General error: {e}")

def schedule_job():
    """Schedule daily send"""
    asyncio.run(send_daily_questions())

def main():
    """Main execution"""
    print("🤖 English Vocabulary Bot started...")
    print(f"⏰ Questions will be sent daily at 09:00 AM")
    print(f"🔧 Using Gemini API for question generation")
    
    # Schedule daily send at 9 AM
    schedule.every().day.at("09:00").do(schedule_job)
    
    # For immediate testing (uncomment):
    # schedule_job()
    
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == '__main__':
    main()