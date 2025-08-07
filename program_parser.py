import requests
from bs4 import BeautifulSoup
import json
import time
import re
from config import programs

class ProgramParser:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_page_content(self, url):
        try:
            print(f"получение страницы: {url}")
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            print(f"статус ответа: {response.status_code}")
            return response.text
        except Exception as e:
            print(f"ошибка при получении страницы {url}: {e}")
            return None
    
    def extract_text_content(self, soup):
        """извлекает весь текстовый контент со страницы"""
        # удаляем скрипты и стили
        for script in soup(["script", "style"]):
            script.decompose()
        
        # получаем весь текст
        text = soup.get_text()
        
        # очищаем от лишних пробелов
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def find_program_info(self, text, program_name):
        """ищет информацию о программе в тексте"""
        info = {
            'description': '',
            'subjects': [],
            'requirements': [],
            'career_prospects': []
        }
        
        # ищем описание программы
        description_patterns = [
            r'программа.*?магистратур[аы].*?(?=\n|\.)',
            r'обучение.*?включает.*?(?=\n|\.)',
            r'студенты.*?изучают.*?(?=\n|\.)',
            r'программа.*?направлена.*?(?=\n|\.)'
        ]
        
        for pattern in description_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
            if matches:
                info['description'] = matches[0][:300] + '...' if len(matches[0]) > 300 else matches[0]
                break
        
        # ищем предметы/дисциплины
        subject_patterns = [
            r'машинное обучение',
            r'нейронные сети',
            r'алгоритмы',
            r'программирование',
            r'анализ данных',
            r'статистика',
            r'математика',
            r'искусственный интеллект',
            r'глубокое обучение',
            r'компьютерное зрение',
            r'обработка естественного языка',
            r'робототехника',
            r'продуктовая аналитика',
            r'управление проектами',
            r'бизнес-аналитика'
        ]
        
        for pattern in subject_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                info['subjects'].append(pattern)
        
        # ищем требования
        requirement_patterns = [
            r'бакалавр.*?диплом',
            r'знание.*?программирования',
            r'математическая подготовка',
            r'английский язык',
            r'портфолио',
            r'мотивационное письмо'
        ]
        
        for pattern in requirement_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                info['requirements'].append(pattern)
        
        # ищем карьерные перспективы
        career_patterns = [
            r'data scientist',
            r'ai разработчик',
            r'программист',
            r'аналитик',
            r'product manager',
            r'исследователь',
            r'консультант'
        ]
        
        for pattern in career_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                info['career_prospects'].append(pattern)
        
        return info
    
    def parse_program_page(self, program_code):
        program_info = programs.get(program_code)
        if not program_info:
            return None
        
        url = program_info['url']
        content = self.get_page_content(url)
        if not content:
            return self.get_default_data(program_code)
        
        soup = BeautifulSoup(content, 'html.parser')
        text = self.extract_text_content(soup)
        
        info = self.find_program_info(text, program_info['name'])
        
        return {
            'name': program_info['name'],
            'code': program_code,
            'url': url,
            'description': info['description'] or self.get_default_description(program_code),
            'subjects': info['subjects'] or self.get_default_subjects(program_code),
            'requirements': info['requirements'] or self.get_default_requirements(program_code),
            'career_prospects': info['career_prospects'] or self.get_default_career_prospects(program_code)
        }
    
    def parse_all_programs(self):
        """всегда парсит данные с сайтов, не сохраняет в файл"""
        all_programs_data = {}
        
        for program_code in programs.keys():
            print(f"парсинг программы: {program_code}")
            program_data = self.parse_program_page(program_code)
            if program_data:
                all_programs_data[program_code] = program_data
            time.sleep(2)  # пауза между запросами
        
        return all_programs_data
    
    def get_programs_data(self):
        """основной метод для получения данных - всегда парсит с сайтов"""
        return self.parse_all_programs()
    
    def get_default_data(self, program_code):
        """возвращает данные по умолчанию для программы"""
        if program_code == 'ai':
            return {
                'name': 'искусственный интеллект',
                'code': 'ai',
                'url': 'https://abit.itmo.ru/program/master/ai',
                'description': 'техническая программа для разработки систем искусственного интеллекта. студенты изучают алгоритмы машинного обучения, нейронные сети, компьютерное зрение и обработку естественного языка.',
                'subjects': ['машинное обучение', 'нейронные сети', 'глубокое обучение', 'компьютерное зрение', 'обработка естественного языка', 'алгоритмы и структуры данных', 'статистика и теория вероятностей', 'программирование на python', 'математический анализ', 'линейная алгебра'],
                'requirements': ['бакалаврский диплом в технической области', 'знание программирования (python, c++)', 'математическая подготовка', 'знание английского языка', 'мотивационное письмо'],
                'career_prospects': ['data scientist', 'ai разработчик', 'исследователь в области ai', 'специалист по машинному обучению', 'разработчик нейронных сетей']
            }
        elif program_code == 'ai_product':
            return {
                'name': 'ai продукт',
                'code': 'ai_product',
                'url': 'https://abit.itmo.ru/program/master/ai_product',
                'description': 'программа для создания и управления ai-продуктами. фокус на бизнес-аспектах искусственного интеллекта, управлении проектами и разработке продуктовых решений.',
                'subjects': ['продуктовая аналитика', 'управление ai-проектами', 'бизнес-модели ai-продуктов', 'машинное обучение для бизнеса', 'анализ данных', 'стратегическое планирование', 'пользовательский опыт', 'этика искусственного интеллекта', 'экономика цифровых платформ', 'управление инновациями'],
                'requirements': ['бакалаврский диплом', 'опыт в управлении или аналитике', 'понимание бизнес-процессов', 'аналитические навыки', 'знание английского языка'],
                'career_prospects': ['product manager', 'ai архитектор', 'руководитель ai-проектов', 'бизнес-аналитик', 'стратегический консультант']
            }
        return None
    
    def get_default_description(self, program_code):
        if program_code == 'ai':
            return 'техническая программа для разработки систем искусственного интеллекта'
        elif program_code == 'ai_product':
            return 'программа для создания и управления ai-продуктами'
        return ''
    
    def get_default_subjects(self, program_code):
        if program_code == 'ai':
            return ['машинное обучение', 'нейронные сети', 'алгоритмы', 'программирование', 'анализ данных']
        elif program_code == 'ai_product':
            return ['продуктовая аналитика', 'управление проектами', 'бизнес-аналитика', 'машинное обучение']
        return []
    
    def get_default_requirements(self, program_code):
        if program_code == 'ai':
            return ['бакалаврский диплом', 'знание программирования', 'математическая подготовка']
        elif program_code == 'ai_product':
            return ['бакалаврский диплом', 'опыт в управлении', 'аналитические навыки']
        return []
    
    def get_default_career_prospects(self, program_code):
        if program_code == 'ai':
            return ['data scientist', 'ai разработчик', 'исследователь']
        elif program_code == 'ai_product':
            return ['product manager', 'ai архитектор', 'бизнес-аналитик']
        return []
    
    def save_data(self, data, filename='programs_data.json'):
        """метод оставлен для совместимости, но не используется"""
        pass
    
    def load_data(self, filename='programs_data.json'):
        """метод оставлен для совместимости, но всегда возвращает None"""
        return None

if __name__ == "__main__":
    parser = ProgramParser()
    data = parser.get_programs_data()
    print("данные получены с сайтов:")
    for program_code, program_data in data.items():
        print(f"{program_code}: {len(program_data.get('subjects', []))} предметов")
