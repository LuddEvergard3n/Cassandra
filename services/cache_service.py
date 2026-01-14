"""
Serviço de cache para resultados de análises.
Evita reprocessamento de cenários idênticos.
"""

import hashlib
import json
from functools import wraps
from typing import Optional, Callable, Any
from core.models.scenario import Scenario


class CacheService:
    """Cache em memória para resultados de análises"""
    
    def __init__(self, max_size: int = 1000):
        """
        Args:
            max_size: Número máximo de itens no cache
        """
        self._cache = {}
        self._access_count = {}
        self._max_size = max_size
    
    def _generate_key(self, scenario: Scenario) -> str:
        """
        Gera chave única para o cenário.
        Usa hash MD5 do nome e parâmetros.
        """
        # Serializa parâmetros de forma determinística
        params_str = json.dumps(scenario.parameters, sort_keys=True)
        data = f"{scenario.name}:{params_str}"
        
        return hashlib.md5(data.encode()).hexdigest()
    
    def get(self, scenario: Scenario) -> Optional[dict]:
        """
        Busca resultado no cache.
        
        Returns:
            Resultado cacheado ou None se não encontrado
        """
        key = self._generate_key(scenario)
        
        if key in self._cache:
            # Incrementa contador de acesso
            self._access_count[key] = self._access_count.get(key, 0) + 1
            return self._cache[key]
        
        return None
    
    def set(self, scenario: Scenario, result: dict) -> None:
        """
        Armazena resultado no cache.
        Implementa política LFU (Least Frequently Used) quando cache está cheio.
        """
        key = self._generate_key(scenario)
        
        # Se cache está cheio, remove item menos usado
        if len(self._cache) >= self._max_size and key not in self._cache:
            self._evict_least_used()
        
        self._cache[key] = result
        self._access_count[key] = 1
    
    def _evict_least_used(self) -> None:
        """Remove item menos frequentemente usado do cache"""
        if not self._access_count:
            return
        
        # Encontra chave com menor contagem de acesso
        least_used_key = min(self._access_count.items(), key=lambda x: x[1])[0]
        
        # Remove do cache
        del self._cache[least_used_key]
        del self._access_count[least_used_key]
    
    def clear(self) -> None:
        """Limpa todo o cache"""
        self._cache.clear()
        self._access_count.clear()
    
    def remove(self, scenario: Scenario) -> bool:
        """
        Remove um cenário específico do cache.
        
        Returns:
            True se removeu, False se não estava no cache
        """
        key = self._generate_key(scenario)
        
        if key in self._cache:
            del self._cache[key]
            del self._access_count[key]
            return True
        
        return False
    
    def size(self) -> int:
        """Retorna número de itens no cache"""
        return len(self._cache)
    
    def get_statistics(self) -> dict:
        """Retorna estatísticas do cache"""
        if not self._access_count:
            return {
                "size": 0,
                "max_size": self._max_size,
                "usage_percent": 0,
                "most_accessed": None,
                "total_accesses": 0
            }
        
        total_accesses = sum(self._access_count.values())
        most_accessed = max(self._access_count.items(), key=lambda x: x[1])
        
        return {
            "size": len(self._cache),
            "max_size": self._max_size,
            "usage_percent": (len(self._cache) / self._max_size) * 100,
            "most_accessed_key": most_accessed[0],
            "most_accessed_count": most_accessed[1],
            "total_accesses": total_accesses,
            "average_accesses": total_accesses / len(self._access_count)
        }


def cached_analysis(cache: CacheService) -> Callable:
    """
    Decorator para cachear resultados de análises.
    
    Uso:
        cache = CacheService()
        
        @cached_analysis(cache)
        def analyze(self, scenario: Scenario):
            # ... análise custosa
            return result
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(self, scenario: Scenario, *args, **kwargs) -> Any:
            # Tenta pegar do cache
            cached_result = cache.get(scenario)
            if cached_result is not None:
                return cached_result
            
            # Executa função original
            result = func(self, scenario, *args, **kwargs)
            
            # Armazena no cache
            cache.set(scenario, result)
            
            return result
        
        return wrapper
    
    return decorator


class PersistentCacheService(CacheService):
    """
    Cache com persistência em disco.
    Mantém cache entre execuções do programa.
    """
    
    def __init__(self, cache_file: str = "cache/analysis_cache.json", max_size: int = 1000):
        super().__init__(max_size)
        self.cache_file = cache_file
        self._load_from_disk()
    
    def _load_from_disk(self) -> None:
        """Carrega cache do disco"""
        try:
            from pathlib import Path
            
            cache_path = Path(self.cache_file)
            
            if cache_path.exists():
                with open(cache_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._cache = data.get("cache", {})
                    self._access_count = data.get("access_count", {})
        except Exception as e:
            print(f"Aviso: Não foi possível carregar cache do disco: {e}")
    
    def _save_to_disk(self) -> None:
        """Salva cache no disco"""
        try:
            from pathlib import Path
            
            cache_path = Path(self.cache_file)
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                "cache": self._cache,
                "access_count": self._access_count
            }
            
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Aviso: Não foi possível salvar cache no disco: {e}")
    
    def set(self, scenario: Scenario, result: dict) -> None:
        """Armazena resultado e persiste no disco"""
        super().set(scenario, result)
        self._save_to_disk()
    
    def clear(self) -> None:
        """Limpa cache da memória e do disco"""
        super().clear()
        self._save_to_disk()
    
    def remove(self, scenario: Scenario) -> bool:
        """Remove do cache e atualiza disco"""
        removed = super().remove(scenario)
        if removed:
            self._save_to_disk()
        return removed
