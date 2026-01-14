"""
Serviço de análise de cenários.
Orquestra validação, avaliação, cache e persistência.
"""

from typing import Optional
from core.models.scenario import Scenario
from core.engines.evaluator import ScenarioEvaluator
from core.validation.validator import ScenarioValidator
from services.cache_service import CacheService
from services.storage_service import StorageService


class AnalysisService:
    """
    Serviço principal de análise.
    Coordena validação, avaliação e armazenamento.
    """
    
    def __init__(
        self, 
        enable_cache: bool = True,
        enable_storage: bool = True,
        cache_service: Optional[CacheService] = None,
        storage_service: Optional[StorageService] = None
    ):
        self.validator = ScenarioValidator()
        self.evaluator = ScenarioEvaluator()
        
        # Cache
        self.enable_cache = enable_cache
        self.cache = cache_service if cache_service else CacheService()
        
        # Storage
        self.enable_storage = enable_storage
        self.storage = storage_service if storage_service else StorageService()

    def analyze(self, scenario: Scenario, use_cache: bool = True) -> dict:
        """
        Analisa um cenário completo.
        
        Args:
            scenario: Cenário a ser analisado
            use_cache: Se True, usa cache quando disponível
        
        Returns:
            Dicionário com resultado da análise
        """
        # Tenta buscar do cache
        if self.enable_cache and use_cache:
            cached_result = self.cache.get(scenario)
            if cached_result is not None:
                cached_result["from_cache"] = True
                return cached_result
        
        # Valida cenário
        if not self.validator.validate(scenario):
            return {"error": "Invalid scenario"}
        
        # Avalia cenário
        result = self.evaluator.evaluate(scenario)
        result["from_cache"] = False
        
        # Armazena no cache
        if self.enable_cache:
            self.cache.set(scenario, result)
        
        # Persiste no storage
        if self.enable_storage:
            try:
                self.storage.save_analysis(scenario, result)
            except Exception as e:
                # Não falha a análise se storage falhar
                print(f"Aviso: Falha ao salvar no storage: {e}")
        
        return result
    
    def get_cache_statistics(self) -> dict:
        """Retorna estatísticas do cache"""
        if not self.enable_cache:
            return {"enabled": False}
        
        stats = self.cache.get_statistics()
        stats["enabled"] = True
        return stats
    
    def get_storage_statistics(self) -> dict:
        """Retorna estatísticas do storage"""
        if not self.enable_storage:
            return {"enabled": False}
        
        stats = self.storage.get_statistics()
        stats["enabled"] = True
        return stats
    
    def clear_cache(self) -> None:
        """Limpa o cache"""
        if self.enable_cache:
            self.cache.clear()
    
    def clear_storage(self) -> int:
        """
        Limpa o histórico de storage.
        
        Returns:
            Número de registros removidos
        """
        if self.enable_storage:
            return self.storage.clear_history()
        return 0
    
    def get_history(self, limit: Optional[int] = None) -> list:
        """
        Retorna histórico de análises.
        
        Args:
            limit: Número máximo de registros
        
        Returns:
            Lista de análises anteriores
        """
        if not self.enable_storage:
            return []
        
        return self.storage.load_history(limit)
    
    def get_scenario_history(self, scenario_name: str) -> list:
        """Retorna histórico de um cenário específico"""
        if not self.enable_storage:
            return []
        
        return self.storage.get_by_name(scenario_name)
