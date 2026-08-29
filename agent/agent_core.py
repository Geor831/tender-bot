import os
import json
import logging
from datetime import datetime
from openai import OpenAI
from agent.agent_config import Config
from agent.agent_prompts import *
from agent.agent_tools import read_file, parse_json_response

logger = logging.getLogger(__name__)

class CommercialAgent:
    def __init__(self):
        self.client = OpenAI(
            api_key=Config.AITUNNEL_KEY,
            base_url=Config.AITUNNEL_BASE_URL
        )
        self.model = Config.AITUNNEL_MODEL
        self.state = {
            "documents_text": "",
            "analysis": {},
            "suppliers": [],
            "economics": {},
            "recommendations": [],
            "final_proposal": ""
        }
    
    def _call_ai(self, prompt: str) -> str:
        """Вызов AI через AI Tunnel"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Ошибка AI: {e}")
            raise
    
    def analyze_documents(self, file_paths: list) -> dict:
        """Шаг 1: Анализ документации"""
        all_text = ""
        for path in file_paths:
            text = read_file(path)
            all_text += f'\n=== {os.path.basename(path)} ===\n{text[:3000]}\n'
        
        self.state["documents_text"] = all_text[:8000]
        
        prompt = PROMPT_ANALYZE.format(documents_text=all_text[:8000])
        response = self._call_ai(prompt)
        analysis = parse_json_response(response)
        self.state["analysis"] = analysis
        return analysis
    
    def search_suppliers(self, user_query: str) -> list:
        """Шаг 2: Поиск поставщиков (заглушка)"""
        suppliers = [
            {'name': 'ООО ТехноПром', 'city': 'Москва', 'website': 'tehnoprom.ru', 'email': 'info@tehnoprom.ru'},
            {'name': 'АО ИндустрияСнаб', 'city': 'СПб', 'website': 'industria-snab.ru', 'email': 'sales@industria.ru'},
            {'name': 'ООО ТД НПО', 'city': 'Екатеринбург', 'website': 'td-npo.ru', 'email': 'zakaz@td-npo.ru'}
        ]
        self.state["suppliers"] = suppliers
        return suppliers
    
    def calculate_economics(self) -> dict:
        """Шаг 3: Расчет экономики"""
        economics = {
            "best_supplier": "ООО ТехноПром",
            "cost_per_unit": 5000,
            "margin": 30,
            "profit_forecast": 150000
        }
        self.state["economics"] = economics
        return economics
    
    def generate_recommendations(self) -> list:
        """Шаг 4: Рекомендации"""
        recommendations = [
            "Рекомендуется выбрать ООО ТехноПром как основного поставщика",
            "Оптимальный объем закупки — 100 единиц",
            "Учесть сроки поставки 14 рабочих дней"
        ]
        self.state["recommendations"] = recommendations
        return recommendations
    
    def generate_proposal(self) -> str:
        """Шаг 5: Генерация КП"""
        prompt = PROMPT_GENERATE.format(
            analysis=json.dumps(self.state["analysis"], ensure_ascii=False),
            requirements=', '.join(self.state["analysis"].get("requirements", [])),
            products=', '.join(self.state["analysis"].get("products", []))
        )
        proposal_text = self._call_ai(prompt)
        self.state["final_proposal"] = proposal_text
        
        filename = f"proposal_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = f"{Config.OUTPUTS_DIR}/{filename}"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("=== КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ ===\n\n")
            f.write(proposal_text)
            f.write("\n\n=== ПОСТАВЩИКИ ===\n")
            for s in self.state["suppliers"]:
                f.write(f"• {s['name']} ({s['city']})\n")
        
        return filepath
    
    def run_pipeline(self, file_paths: list, user_query: str) -> dict:
        """Запуск всех 5 шагов"""
        try:
            self.analyze_documents(file_paths)
            self.search_suppliers(user_query)
            self.calculate_economics()
            self.generate_recommendations()
            proposal_file = self.generate_proposal()
            
            return {
                "status": "success",
                "analysis": self.state["analysis"],
                "suppliers": self.state["suppliers"],
                "recommendations": self.state["recommendations"],
                "proposal_file": proposal_file
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }