import os
from dotenv import load_dotenv

load_dotenv()

telegram_token = os.getenv('TELEGRAM_TOKEN')
openai_api_key = os.getenv('OPENAI_API_KEY')

programs = {
    'ai': {
        'name': 'искусственный интеллект',
        'url': 'https://abit.itmo.ru/program/master/ai',
        'code': 'ai'
    },
    'ai_product': {
        'name': 'ai продукт',
        'url': 'https://abit.itmo.ru/program/master/ai_product',
        'code': 'ai_product'
    }
}

system_prompt = """ты - помощник для абитуриентов магистратуры итмо. ты помогаешь выбрать между программами "искусственный интеллект" и "ai продукт". 
отвечай только на вопросы, связанные с этими программами и обучением в итмо. если вопрос не связан с магистратурой итмо, вежливо перенаправь разговор к теме обучения.
используй информацию из учебных планов программ для дачи рекомендаций."""
