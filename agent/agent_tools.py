import os
import re
import json
import PyPDF2
from docx import Document

def read_file(file_path: str) -> str:
    """Читает файл (PDF, DOCX, TXT)"""
    ext = os.path.splitext(file_path)[1].lower()
    
    try:
        if ext == '.pdf':
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                return '\n'.join([page.extract_text() for page in reader.pages])
        
        elif ext == '.docx':
            doc = Document(file_path)
            return '\n'.join([p.text for p in doc.paragraphs])
        
        elif ext == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        else:
            return f'[Неподдерживаемый формат: {ext}]'
    
    except Exception as e:
        return f'[Ошибка чтения: {e}]'

def parse_json_response(text: str) -> dict:
    """Парсит JSON из ответа AI"""
    try:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return json.loads(text)
    except:
        return {}