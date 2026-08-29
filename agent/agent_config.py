import os
from dotenv import load_dotenv

# Загружаем .env
load_dotenv()

class Config:
    # Telegram
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    
    # AI Tunnel
    AITUNNEL_KEY = os.getenv("AITUNNEL_API_KEY")
    AITUNNEL_MODEL = "deepseek-v4-flash"
    AITUNNEL_BASE_URL = "https://api.aitunnel.ru/v1"
    
    # Папки
    DOWNLOADS_DIR = "downloads"
    OUTPUTS_DIR = "outputs"
    TEMPLATES_DIR = "templates"
    
    @classmethod
    def init_dirs(cls):
        """Создаёт необходимые папки"""
        for dir_path in [cls.DOWNLOADS_DIR, cls.OUTPUTS_DIR, cls.TEMPLATES_DIR]:
            os.makedirs(dir_path, exist_ok=True)