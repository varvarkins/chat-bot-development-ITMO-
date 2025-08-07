from openai import OpenAI
from config import openai_api_key, system_prompt
import json

class AIAssistant:
    def __init__(self):
        if openai_api_key:
            self.client = OpenAI(api_key=openai_api_key)
        else:
            print("предупреждение: openai api ключ не найден")
            self.client = None
    
    def format_programs_context(self, programs_data):
        context = "информация о магистерских программах итмо:\n\n"
        
        for program_code, program_data in programs_data.items():
            context += f"программа: {program_data['name']}\n"
            context += f"код: {program_code}\n"
            
            if program_data.get('description'):
                context += f"описание: {program_data['description']}\n"
            
            if program_data.get('subjects'):
                context += "основные дисциплины:\n"
                for subject in program_data['subjects'][:5]:
                    context += f"- {subject}\n"
            
            if program_data.get('requirements'):
                context += "требования:\n"
                for req in program_data['requirements'][:3]:
                    context += f"- {req}\n"
            
            if program_data.get('career_prospects'):
                context += "карьерные перспективы:\n"
                for career in program_data['career_prospects'][:3]:
                    context += f"- {career}\n"
            
            context += "\n" + "="*50 + "\n\n"
        
        return context
    
    def get_response(self, user_message, programs_data, user_context=""):
        if not self.client:
            return self.get_fallback_response(user_message, programs_data)
        
        try:
            programs_context = self.format_programs_context(programs_data)
            
            full_context = f"{system_prompt}\n\n{programs_context}"
            if user_context:
                full_context += f"\nконтекст пользователя: {user_context}"
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": full_context},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            print(f"ошибка при обращении к openai api: {e}")
            return self.get_fallback_response(user_message, programs_data)
    
    def get_fallback_response(self, user_message, programs_data):
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ['привет', 'здравствуй', 'начать']):
            return "привет! я помогу тебе выбрать магистерскую программу в итмо. у нас есть две программы: 'искусственный интеллект' и 'ai продукт'. что тебя интересует?"
        
        elif any(word in message_lower for word in ['искусственный интеллект', 'ai программа']):
            ai_data = programs_data.get('ai', {})
            return f"программа 'искусственный интеллект' фокусируется на разработке ai систем. {ai_data.get('description', 'изучаются алгоритмы машинного обучения, нейронные сети и анализ данных.')}"
        
        elif any(word in message_lower for word in ['ai продукт', 'продукт']):
            ai_product_data = programs_data.get('ai_product', {})
            return f"программа 'ai продукт' направлена на создание продуктов на основе ai. {ai_product_data.get('description', 'изучается разработка ai-продуктов, управление проектами и бизнес-аспекты ai.')}"
        
        elif any(word in message_lower for word in ['разница', 'отличие', 'сравнить']):
            return "основная разница: 'искусственный интеллект' - техническая программа для разработчиков ai, 'ai продукт' - для создания и управления ai-продуктами. что тебе ближе - разработка или продуктовая работа?"
        
        elif any(word in message_lower for word in ['предметы', 'дисциплины', 'курсы']):
            return "в программе 'искусственный интеллект' изучают алгоритмы, машинное обучение, нейронные сети. в 'ai продукт' - разработку продуктов, управление проектами, бизнес-модели ai."
        
        elif any(word in message_lower for word in ['карьера', 'работа', 'профессия']):
            return "выпускники 'искусственного интеллекта' работают ai-разработчиками, data scientists. выпускники 'ai продукт' - product managers, ai-архитекторы, руководители ai-проектов."
        
        else:
            return "извини, я специализируюсь только на вопросах по магистерским программам итмо. могу рассказать о программах 'искусственный интеллект' и 'ai продукт', их предметах, карьерных перспективах и требованиях."
    
    def get_recommendation(self, user_background, programs_data):
        background_lower = user_background.lower()
        
        if any(word in background_lower for word in ['программирование', 'разработка', 'код', 'алгоритм']):
            return "тебе подойдет программа 'искусственный интеллект'. твой технический бэкграунд поможет в изучении алгоритмов машинного обучения и разработке ai систем."
        
        elif any(word in background_lower for word in ['менеджмент', 'бизнес', 'продукт', 'проект']):
            return "тебе подойдет программа 'ai продукт'. твой опыт в управлении поможет в создании и развитии ai-продуктов, управлении ai-проектами."
        
        elif any(word in background_lower for word in ['математика', 'статистика', 'анализ']):
            return "обе программы подходят, но 'искусственный интеллект' больше использует математику в алгоритмах. 'ai продукт' применяет аналитику в принятии решений о продуктах."
        
        else:
            return "расскажи подробнее о своем образовании и опыте, чтобы я мог дать более точную рекомендацию по выбору программы."
