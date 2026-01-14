"""
Serviço de comparação entre cenários.
Fornece análises objetivas de diferenças e similaridades.
"""

from core.models.scenario import Scenario
from typing import Dict, List, Any, Set


class ComparisonService:
    """Compara cenários de forma objetiva e neutra"""
    
    def compare(self, scenario_a: Scenario, scenario_b: Scenario) -> dict:
        """
        Compara dois cenários objetivamente.
        
        Returns:
            Dicionário com análise de diferenças e similaridades
        """
        params_a = set(scenario_a.parameters.keys())
        params_b = set(scenario_b.parameters.keys())
        
        common = params_a & params_b
        unique_a = params_a - params_b
        unique_b = params_b - params_a
        
        # Calcula overlap
        total_unique = len(params_a | params_b)
        overlap = len(common) / total_unique if total_unique > 0 else 0
        
        return {
            "scenarios": [scenario_a.name, scenario_b.name],
            "parameter_analysis": {
                "common_parameters": sorted(list(common)),
                "unique_to_first": sorted(list(unique_a)),
                "unique_to_second": sorted(list(unique_b)),
                "overlap_ratio": round(overlap, 2)
            },
            "value_differences": self._find_value_differences(scenario_a, scenario_b, common),
            "structural_similarity": self._calculate_structural_similarity(scenario_a, scenario_b)
        }
    
    def compare_multiple(self, scenarios: List[Scenario]) -> dict:
        """
        Compara múltiplos cenários.
        
        Args:
            scenarios: Lista de cenários a comparar
        
        Returns:
            Análise agregada de todos os cenários
        """
        if len(scenarios) < 2:
            return {"error": "Necessário pelo menos 2 cenários para comparação"}
        
        all_params = set()
        param_frequency = {}
        
        for scenario in scenarios:
            params = set(scenario.parameters.keys())
            all_params.update(params)
            
            for param in params:
                param_frequency[param] = param_frequency.get(param, 0) + 1
        
        # Parâmetros comuns a todos
        common_to_all = [
            param for param, freq in param_frequency.items() 
            if freq == len(scenarios)
        ]
        
        # Parâmetros únicos
        unique_params = [
            param for param, freq in param_frequency.items() 
            if freq == 1
        ]
        
        return {
            "scenario_count": len(scenarios),
            "scenario_names": [s.name for s in scenarios],
            "parameter_analysis": {
                "total_unique_parameters": len(all_params),
                "common_to_all": sorted(common_to_all),
                "unique_parameters": sorted(unique_params),
                "parameter_frequency": dict(sorted(param_frequency.items()))
            },
            "diversity_score": self._calculate_diversity_score(scenarios)
        }
    
    def _find_value_differences(
        self, 
        scenario_a: Scenario, 
        scenario_b: Scenario,
        common_params: Set[str]
    ) -> List[Dict[str, Any]]:
        """Identifica diferenças em parâmetros comuns"""
        differences = []
        
        for param in sorted(common_params):
            val_a = scenario_a.parameters[param]
            val_b = scenario_b.parameters[param]
            
            if val_a != val_b:
                differences.append({
                    "parameter": param,
                    "first_value": val_a,
                    "second_value": val_b,
                    "type_match": type(val_a) == type(val_b)
                })
        
        return differences
    
    def _calculate_structural_similarity(
        self, 
        scenario_a: Scenario, 
        scenario_b: Scenario
    ) -> float:
        """
        Calcula similaridade estrutural entre cenários.
        Considera tanto parâmetros quanto valores.
        """
        params_a = set(scenario_a.parameters.keys())
        params_b = set(scenario_b.parameters.keys())
        
        # Similaridade de parâmetros (Jaccard)
        union = params_a | params_b
        intersection = params_a & params_b
        
        if not union:
            return 0.0
        
        param_similarity = len(intersection) / len(union)
        
        # Similaridade de valores (nos parâmetros comuns)
        common = intersection
        if not common:
            return param_similarity
        
        matching_values = sum(
            1 for param in common 
            if scenario_a.parameters[param] == scenario_b.parameters[param]
        )
        
        value_similarity = matching_values / len(common)
        
        # Média ponderada
        total_similarity = (param_similarity * 0.6) + (value_similarity * 0.4)
        
        return round(total_similarity, 2)
    
    def _calculate_diversity_score(self, scenarios: List[Scenario]) -> float:
        """
        Calcula score de diversidade entre múltiplos cenários.
        Maior score indica cenários mais diversos.
        """
        if len(scenarios) < 2:
            return 0.0
        
        # Conta parâmetros únicos vs total
        all_params = []
        for scenario in scenarios:
            all_params.extend(scenario.parameters.keys())
        
        unique_count = len(set(all_params))
        total_count = len(all_params)
        
        if total_count == 0:
            return 0.0
        
        diversity = unique_count / total_count
        return round(diversity, 2)
    
    def find_similar_scenarios(
        self, 
        target: Scenario, 
        candidates: List[Scenario],
        threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Encontra cenários similares ao target.
        
        Args:
            target: Cenário de referência
            candidates: Lista de cenários candidatos
            threshold: Limiar mínimo de similaridade (0.0 a 1.0)
        
        Returns:
            Lista de cenários similares com suas métricas
        """
        similar = []
        
        for candidate in candidates:
            if candidate.name == target.name:
                continue
            
            similarity = self._calculate_structural_similarity(target, candidate)
            
            if similarity >= threshold:
                similar.append({
                    "scenario": candidate.name,
                    "similarity_score": similarity,
                    "common_parameters": len(
                        set(target.parameters.keys()) & 
                        set(candidate.parameters.keys())
                    )
                })
        
        # Ordena por similaridade decrescente
        similar.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return similar
