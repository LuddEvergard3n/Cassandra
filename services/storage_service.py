"""
Serviço de persistência de dados.
Armazena cenários e resultados em JSON.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from core.models.scenario import Scenario


class StorageService:
    """Gerencia persistência de cenários e resultados"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
    
    def save_analysis(self, scenario: Scenario, result: dict) -> str:
        """
        Salva cenário e resultado com timestamp.
        Retorna o filepath do arquivo criado.
        """
        timestamp = datetime.now().isoformat()
        data = {
            "timestamp": timestamp,
            "scenario": {
                "name": scenario.name,
                "parameters": scenario.parameters
            },
            "result": result
        }
        
        # Gera nome de arquivo seguro
        safe_name = scenario.name.replace(' ', '_').replace('/', '_')
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{safe_name}.json"
        filepath = self.data_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def load_history(self, limit: Optional[int] = None) -> List[dict]:
        """
        Carrega histórico de análises.
        
        Args:
            limit: Número máximo de registros a retornar (mais recentes primeiro)
        
        Returns:
            Lista de dicionários com análises
        """
        history = []
        
        for filepath in sorted(self.data_dir.glob("*.json"), reverse=True):
            try:
                with open(filepath, encoding='utf-8') as f:
                    data = json.load(f)
                    history.append(data)
                    
                if limit and len(history) >= limit:
                    break
            except (json.JSONDecodeError, IOError) as e:
                # Ignora arquivos corrompidos
                print(f"Aviso: Não foi possível ler {filepath}: {e}")
                continue
        
        return history
    
    def get_by_name(self, scenario_name: str) -> List[dict]:
        """Retorna todas as análises de um cenário específico"""
        history = self.load_history()
        return [
            item for item in history 
            if item.get("scenario", {}).get("name") == scenario_name
        ]
    
    def clear_history(self) -> int:
        """
        Remove todos os arquivos de histórico.
        Retorna o número de arquivos removidos.
        """
        count = 0
        for filepath in self.data_dir.glob("*.json"):
            filepath.unlink()
            count += 1
        return count
    
    def get_statistics(self) -> dict:
        """Retorna estatísticas sobre o histórico"""
        history = self.load_history()
        
        if not history:
            return {
                "total_analyses": 0,
                "unique_scenarios": 0,
                "date_range": None
            }
        
        scenarios = set(item["scenario"]["name"] for item in history)
        timestamps = [item["timestamp"] for item in history]
        
        return {
            "total_analyses": len(history),
            "unique_scenarios": len(scenarios),
            "date_range": {
                "oldest": min(timestamps),
                "newest": max(timestamps)
            },
            "scenarios": list(scenarios)
        }
