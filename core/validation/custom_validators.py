"""
Sistema de validação customizável.
Permite criar e combinar regras de validação.
"""

from typing import Callable, List, Dict, Any
from core.models.scenario import Scenario


class ValidationRule:
    """
    Regra de validação individual.
    
    Args:
        name: Nome identificador da regra
        validator: Função que recebe Scenario e retorna bool
        message: Mensagem de erro quando validação falha
        severity: Severidade ('error' ou 'warning')
    """
    
    def __init__(
        self, 
        name: str, 
        validator: Callable[[Scenario], bool], 
        message: str,
        severity: str = "error"
    ):
        self.name = name
        self.validator = validator
        self.message = message
        self.severity = severity
    
    def validate(self, scenario: Scenario) -> tuple[bool, str]:
        """
        Executa validação.
        
        Returns:
            Tupla (válido, mensagem)
        """
        try:
            is_valid = self.validator(scenario)
            return is_valid, "" if is_valid else self.message
        except Exception as e:
            return False, f"Erro na validação {self.name}: {str(e)}"


class CustomValidator:
    """
    Validador customizável que agrega múltiplas regras.
    """
    
    def __init__(self):
        self.rules: List[ValidationRule] = []
    
    def add_rule(self, rule: ValidationRule) -> None:
        """Adiciona uma regra de validação"""
        self.rules.append(rule)
    
    def add_rules(self, rules: List[ValidationRule]) -> None:
        """Adiciona múltiplas regras de uma vez"""
        self.rules.extend(rules)
    
    def remove_rule(self, name: str) -> bool:
        """
        Remove uma regra pelo nome.
        
        Returns:
            True se removeu, False se não encontrou
        """
        initial_length = len(self.rules)
        self.rules = [r for r in self.rules if r.name != name]
        return len(self.rules) < initial_length
    
    def validate(self, scenario: Scenario) -> dict:
        """
        Valida cenário contra todas as regras.
        
        Returns:
            Dicionário com resultados da validação
        """
        results = []
        errors = []
        warnings = []
        
        for rule in self.rules:
            is_valid, message = rule.validate(scenario)
            
            result = {
                "rule": rule.name,
                "valid": is_valid,
                "message": message,
                "severity": rule.severity
            }
            results.append(result)
            
            if not is_valid:
                if rule.severity == "error":
                    errors.append(message)
                else:
                    warnings.append(message)
        
        all_valid = len(errors) == 0
        
        return {
            "valid": all_valid,
            "errors": errors,
            "warnings": warnings,
            "rule_results": results
        }
    
    def clear_rules(self) -> None:
        """Remove todas as regras"""
        self.rules.clear()
    
    def get_rule_count(self) -> int:
        """Retorna número de regras ativas"""
        return len(self.rules)


# Factory functions para regras comuns

def min_parameters_rule(min_count: int) -> ValidationRule:
    """Cria regra que valida quantidade mínima de parâmetros"""
    def validator(scenario: Scenario) -> bool:
        return len(scenario.parameters) >= min_count
    
    return ValidationRule(
        name=f"min_{min_count}_parameters",
        validator=validator,
        message=f"Cenário deve ter pelo menos {min_count} parâmetros"
    )


def max_parameters_rule(max_count: int) -> ValidationRule:
    """Cria regra que valida quantidade máxima de parâmetros"""
    def validator(scenario: Scenario) -> bool:
        return len(scenario.parameters) <= max_count
    
    return ValidationRule(
        name=f"max_{max_count}_parameters",
        validator=validator,
        message=f"Cenário não pode ter mais de {max_count} parâmetros"
    )


def required_parameters_rule(required_params: List[str]) -> ValidationRule:
    """Cria regra que valida presença de parâmetros obrigatórios"""
    def validator(scenario: Scenario) -> bool:
        scenario_params = set(scenario.parameters.keys())
        required_set = set(required_params)
        return required_set.issubset(scenario_params)
    
    params_str = ", ".join(required_params)
    return ValidationRule(
        name="required_parameters",
        validator=validator,
        message=f"Parâmetros obrigatórios faltando: {params_str}"
    )


def name_length_rule(min_length: int = 1, max_length: int = 100) -> ValidationRule:
    """Cria regra que valida comprimento do nome"""
    def validator(scenario: Scenario) -> bool:
        name_len = len(scenario.name.strip())
        return min_length <= name_len <= max_length
    
    return ValidationRule(
        name="name_length",
        validator=validator,
        message=f"Nome deve ter entre {min_length} e {max_length} caracteres"
    )


def no_empty_values_rule(severity: str = "warning") -> ValidationRule:
    """Cria regra que verifica valores vazios"""
    def validator(scenario: Scenario) -> bool:
        for value in scenario.parameters.values():
            if not str(value).strip():
                return False
        return True
    
    return ValidationRule(
        name="no_empty_values",
        validator=validator,
        message="Cenário contém valores vazios",
        severity=severity
    )


def parameter_type_rule(param_name: str, expected_type: type) -> ValidationRule:
    """Cria regra que valida tipo de um parâmetro específico"""
    def validator(scenario: Scenario) -> bool:
        if param_name not in scenario.parameters:
            return True  # Se não existe, não valida tipo
        
        value = scenario.parameters[param_name]
        
        # Tenta conversão para o tipo esperado
        try:
            if expected_type == int:
                int(value)
            elif expected_type == float:
                float(value)
            elif expected_type == bool:
                str(value).lower() in ('true', 'false', 'yes', 'no', '1', '0')
            return True
        except (ValueError, TypeError):
            return False
    
    return ValidationRule(
        name=f"{param_name}_type_{expected_type.__name__}",
        validator=validator,
        message=f"Parâmetro '{param_name}' deve ser do tipo {expected_type.__name__}"
    )


def parameter_range_rule(
    param_name: str, 
    min_value: float, 
    max_value: float
) -> ValidationRule:
    """Cria regra que valida range numérico de um parâmetro"""
    def validator(scenario: Scenario) -> bool:
        if param_name not in scenario.parameters:
            return True
        
        try:
            value = float(scenario.parameters[param_name])
            return min_value <= value <= max_value
        except (ValueError, TypeError):
            return False
    
    return ValidationRule(
        name=f"{param_name}_range",
        validator=validator,
        message=f"Parâmetro '{param_name}' deve estar entre {min_value} e {max_value}"
    )


def custom_function_rule(
    name: str,
    validator_func: Callable[[Scenario], bool],
    message: str,
    severity: str = "error"
) -> ValidationRule:
    """Cria regra com função customizada"""
    return ValidationRule(
        name=name,
        validator=validator_func,
        message=message,
        severity=severity
    )
