import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from config import telegram_token
from ai_assistant import AIAssistant
from program_parser import ProgramParser
import json

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class ITMOBot:
    def __init__(self):
        self.parser = ProgramParser()
        self.ai_assistant = AIAssistant()
        self.user_sessions = {}
        
        # всегда получаем данные с сайтов
        print("получение данных с сайтов итмо...")
        self.programs_data = self.parser.get_programs_data()
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        self.user_sessions[user_id] = {
            'state': 'main_menu',
            'background': '',
            'preferences': []
        }
        
        keyboard = [
            [InlineKeyboardButton("расскажи о программах", callback_data='programs_info')],
            [InlineKeyboardButton("сравнить программы", callback_data='compare_programs')],
            [InlineKeyboardButton("получить рекомендацию", callback_data='get_recommendation')],
            [InlineKeyboardButton("задать вопрос", callback_data='ask_question')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "привет! я помогу тебе выбрать магистерскую программу в итмо. "
            "у нас есть две программы: 'искусственный интеллект' и 'ai продукт'. "
            "что тебя интересует?",
            reply_markup=reply_markup
        )
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {'state': 'main_menu', 'background': '', 'preferences': []}
        
        if query.data == 'programs_info':
            await self.show_programs_info(query)
        elif query.data == 'compare_programs':
            await self.compare_programs(query)
        elif query.data == 'get_recommendation':
            await self.start_recommendation(query)
        elif query.data == 'ask_question':
            await self.start_question_mode(query)
        elif query.data.startswith('program_'):
            await self.show_program_details(query)
    
    async def show_programs_info(self, query):
        keyboard = [
            [InlineKeyboardButton("искусственный интеллект", callback_data='program_ai')],
            [InlineKeyboardButton("ai продукт", callback_data='program_ai_product')],
            [InlineKeyboardButton("назад", callback_data='back_to_main')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "выбери программу для получения подробной информации:",
            reply_markup=reply_markup
        )
    
    async def show_program_details(self, query):
        program_code = query.data.split('_')[1]
        program_data = self.programs_data.get(program_code, {})
        
        text = f"📚 {program_data.get('name', 'Программа')}\n\n"
        
        if program_data.get('description'):
            text += f"📝 {program_data['description']}\n\n"
        
        if program_data.get('subjects'):
            text += "📖 основные дисциплины:\n"
            for subject in program_data['subjects'][:5]:
                text += f"• {subject}\n"
            text += "\n"
        
        if program_data.get('requirements'):
            text += "📋 требования:\n"
            for req in program_data['requirements'][:3]:
                text += f"• {req}\n"
            text += "\n"
        
        if program_data.get('career_prospects'):
            text += "💼 карьерные перспективы:\n"
            for career in program_data['career_prospects'][:3]:
                text += f"• {career}\n"
        
        keyboard = [
            [InlineKeyboardButton("назад к программам", callback_data='programs_info')],
            [InlineKeyboardButton("главное меню", callback_data='back_to_main')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def compare_programs(self, query):
        ai_data = self.programs_data.get('ai', {})
        ai_product_data = self.programs_data.get('ai_product', {})
        
        text = "🔍 сравнение программ:\n\n"
        text += "🤖 ИСКУССТВЕННЫЙ ИНТЕЛЛЕКТ:\n"
        text += f"• {ai_data.get('description', 'Техническая программа для разработки AI систем')}\n"
        text += "• фокус на алгоритмах и разработке\n"
        text += "• карьера: AI-разработчик, Data Scientist\n\n"
        
        text += "📱 AI ПРОДУКТ:\n"
        text += f"• {ai_product_data.get('description', 'Программа для создания AI-продуктов')}\n"
        text += "• фокус на продуктах и управлении\n"
        text += "• карьера: Product Manager, AI-архитектор\n\n"
        
        text += "💡 основная разница:\n"
        text += "• 'ИИ' - для тех, кто хочет разрабатывать AI\n"
        text += "• 'AI Продукт' - для тех, кто хочет создавать AI-продукты"
        
        keyboard = [
            [InlineKeyboardButton("получить рекомендацию", callback_data='get_recommendation')],
            [InlineKeyboardButton("главное меню", callback_data='back_to_main')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def start_recommendation(self, query):
        user_id = query.from_user.id
        self.user_sessions[user_id]['state'] = 'waiting_background'
        
        await query.edit_message_text(
            "расскажи о своем образовании и опыте. например:\n"
            "• какое у тебя образование?\n"
            "• есть ли опыт в программировании?\n"
            "• чем занимаешься сейчас?\n"
            "• какие у тебя карьерные цели?\n\n"
            "это поможет мне дать точную рекомендацию."
        )
    
    async def start_question_mode(self, query):
        user_id = query.from_user.id
        self.user_sessions[user_id]['state'] = 'question_mode'
        
        await query.edit_message_text(
            "задай любой вопрос о магистерских программах итмо. "
            "я отвечу на основе информации о программах 'искусственный интеллект' и 'ai продукт'.\n\n"
            "например:\n"
            "• какие предметы изучают?\n"
            "• какие требования для поступления?\n"
            "• где работают выпускники?"
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        message_text = update.message.text
        
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {'state': 'main_menu', 'background': '', 'preferences': []}
        
        session = self.user_sessions[user_id]
        
        if session['state'] == 'waiting_background':
            session['background'] = message_text
            session['state'] = 'main_menu'
            
            recommendation = self.ai_assistant.get_recommendation(message_text, self.programs_data)
            
            keyboard = [
                [InlineKeyboardButton("узнать больше о программе", callback_data='programs_info')],
                [InlineKeyboardButton("задать вопрос", callback_data='ask_question')],
                [InlineKeyboardButton("главное меню", callback_data='back_to_main')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"спасибо за информацию! {recommendation}",
                reply_markup=reply_markup
            )
        
        elif session['state'] == 'question_mode':
            response = self.ai_assistant.get_response(message_text, self.programs_data, session.get('background', ''))
            
            keyboard = [
                [InlineKeyboardButton("задать еще вопрос", callback_data='ask_question')],
                [InlineKeyboardButton("главное меню", callback_data='back_to_main')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(response, reply_markup=reply_markup)
        
        else:
            # общий режим - отвечаем на любые вопросы
            response = self.ai_assistant.get_response(message_text, self.programs_data, session.get('background', ''))
            
            keyboard = [
                [InlineKeyboardButton("расскажи о программах", callback_data='programs_info')],
                [InlineKeyboardButton("получить рекомендацию", callback_data='get_recommendation')],
                [InlineKeyboardButton("задать вопрос", callback_data='ask_question')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(response, reply_markup=reply_markup)
    
    async def back_to_main(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        if user_id in self.user_sessions:
            self.user_sessions[user_id]['state'] = 'main_menu'
        
        keyboard = [
            [InlineKeyboardButton("расскажи о программах", callback_data='programs_info')],
            [InlineKeyboardButton("сравнить программы", callback_data='compare_programs')],
            [InlineKeyboardButton("получить рекомендацию", callback_data='get_recommendation')],
            [InlineKeyboardButton("задать вопрос", callback_data='ask_question')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "выбери, что тебя интересует:",
            reply_markup=reply_markup
        )
    
    def run(self):
        if not telegram_token:
            print("ошибка: telegram token не найден в переменных окружения")
            return
        
        application = Application.builder().token(telegram_token).build()
        
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CallbackQueryHandler(self.handle_callback))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        print("бот запущен...")
        application.run_polling()

if __name__ == "__main__":
    bot = ITMOBot()
    bot.run()
