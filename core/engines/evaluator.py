from core.models.scenario import Scenario
from typing import Dict, Any, List


class ScenarioEvaluator:
    """
    Núcleo lógico mínimo.
    Não decide.
    Não recomenda.
    Apenas avalia coerência estrutural.
    """

    def evaluate(self, scenario: Scenario) -> dict:
        params = scenario.parameters
        param_count = len(params)
        
        # Análise de completude
        completeness = self._calculate_completeness(params)
        
        # Detecção de valores vazios ou inválidos
        empty_values = self._find_empty_values(params)
        
        # Análise de tipos de dados
        type_distribution = self._analyze_types(params)
        
        # Métricas de qualidade
        quality_score = self._calculate_quality_score(completeness, empty_values)
        
        return {
            "scenario": scenario.name,
            "metrics": {
                "parameter_count": param_count,
                "completeness_score": completeness,
                "quality_score": quality_score,
                "empty_values": empty_values,
                "type_distribution": type_distribution
            },
            "status": self._determine_status(param_count, empty_values)
        }
    
    def _calculate_completeness(self, params: Dict[str, Any]) -> float:
        """
        Calcula score de completude (0.0 a 1.0).
        Considera parâmetros preenchidos vs vazios.
        """
        if not params:
            return 0.0
        
        filled = sum(1 for v in params.values() if self._is_filled(v))
        return filled / len(params)
    
    def _is_filled(self, value: Any) -> bool:
        """Verifica se um valor está preenchido"""
        if value is None:
            return False
        
        str_value = str(value).strip()
        return len(str_value) > 0
    
    def _find_empty_values(self, params: Dict[str, Any]) -> List[str]:
        """Retorna lista de chaves com valores vazios"""
        return [k for k, v in params.items() if not self._is_filled(v)]
    
    def _analyze_types(self, params: Dict[str, Any]) -> Dict[str, int]:
        """
        Analisa distribuição de tipos de dados.
        Classifica valores em: numeric, float, boolean, text, null.
        """
        types = {}
        
        for value in params.values():
            value_type = self._classify_type(value)
            types[value_type] = types.get(value_type, 0) + 1
        
        return types
    
    def _classify_type(self, value: Any) -> str:
        """Classifica o tipo de um valor"""
        if value is None:
            return "null"
        
        str_value = str(value).strip()
        
        if not str_value:
            return "empty"
        
        # Verifica boolean
        if str_value.lower() in ('true', 'false', 'yes', 'no'):
            return "boolean"
        
        # Verifica numeric
        if str_value.isdigit() or (str_value[0] == '-' and str_value[1:].isdigit()):
            return "numeric"
        
        # Verifica float
        try:
            float(str_value)
            return "float"
        except ValueError:
            pass
        
        return "text"
    
    def _calculate_quality_score(self, completeness: float, empty_values: List[str]) -> float:
        """
        Calcula score de qualidade baseado em múltiplos fatores.
        Retorna valor entre 0.0 e 1.0.
        """
        # Penaliza valores vazios mais severamente
        empty_penalty = len(empty_values) * 0.1
        
        # Score base é a completude
        quality = completeness
        
        # Aplica penalidade
        quality = max(0.0, quality - empty_penalty)
        
        return round(quality, 2)
    
    def _determine_status(self, count: int, empty_values: List[str]) -> str:
        """
        Determina o status do cenário.
        Possíveis valores: empty, incomplete, valid.
        """
        if count == 0:
            return "empty"
        elif empty_values:
            return "incomplete"
        else:
            return "valid"
