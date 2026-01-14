#!/usr/bin/env python3
"""
Script de validação - Testa todos os componentes do sistema
"""

import sys
from core.models.scenario import Scenario
from core.validation.validator import ScenarioValidator
from core.engines.evaluator import ScenarioEvaluator
from services.analysis_service import AnalysisService


def test_scenario_model():
    """Testa o modelo Scenario"""
    print("🧪 Testando Scenario...")
    
    # Teste 1: Criação básica
    scenario = Scenario(
        name="Teste",
        parameters={"key": "value"}
    )
    assert scenario.name == "Teste"
    assert scenario.parameters == {"key": "value"}
    print("  ✓ Criação básica")
    
    # Teste 2: Imutabilidade
    try:
        scenario.name = "Novo Nome"
        print("  ❌ Imutabilidade não funciona!")
        return False
    except:
        print("  ✓ Imutabilidade funcionando")
    
    # Teste 3: Método describe
    description = scenario.describe()
    assert "Teste" in description
    assert "key" in description
    print("  ✓ Método describe()")
    
    return True


def test_validator():
    """Testa o ScenarioValidator"""
    print("\n🧪 Testando ScenarioValidator...")
    
    validator = ScenarioValidator()
    
    # Teste 1: Cenário válido
    valid_scenario = Scenario(
        name="Válido",
        parameters={"a": 1}
    )
    assert validator.validate(valid_scenario) == True
    print("  ✓ Valida cenário válido")
    
    # Teste 2: Nome vazio
    invalid_name = Scenario(
        name="",
        parameters={"a": 1}
    )
    assert validator.validate(invalid_name) == False
    print("  ✓ Rejeita nome vazio")
    
    # Teste 3: Nome só com espaços
    invalid_name2 = Scenario(
        name="   ",
        parameters={"a": 1}
    )
    assert validator.validate(invalid_name2) == False
    print("  ✓ Rejeita nome com apenas espaços")
    
    return True


def test_evaluator():
    """Testa o ScenarioEvaluator"""
    print("\n🧪 Testando ScenarioEvaluator...")
    
    evaluator = ScenarioEvaluator()
    
    # Teste 1: Cenário com parâmetros
    scenario1 = Scenario(
        name="Com Parâmetros",
        parameters={"a": 1, "b": 2, "c": 3}
    )
    result1 = evaluator.evaluate(scenario1)
    assert result1["scenario"] == "Com Parâmetros"
    assert result1["parameter_count"] == 3
    assert result1["status"] == "valid"
    print("  ✓ Avalia cenário com parâmetros")
    
    # Teste 2: Cenário vazio
    scenario2 = Scenario(
        name="Vazio",
        parameters={}
    )
    result2 = evaluator.evaluate(scenario2)
    assert result2["parameter_count"] == 0
    assert result2["status"] == "empty"
    print("  ✓ Detecta cenário vazio")
    
    return True


def test_analysis_service():
    """Testa o AnalysisService"""
    print("\n🧪 Testando AnalysisService...")
    
    service = AnalysisService()
    
    # Teste 1: Análise bem-sucedida
    scenario1 = Scenario(
        name="Análise Completa",
        parameters={"x": 10, "y": 20}
    )
    result1 = service.analyze(scenario1)
    assert "error" not in result1
    assert result1["parameter_count"] == 2
    print("  ✓ Análise bem-sucedida")
    
    # Teste 2: Cenário inválido
    scenario2 = Scenario(
        name="",
        parameters={"a": 1}
    )
    result2 = service.analyze(scenario2)
    assert "error" in result2
    assert result2["error"] == "Invalid scenario"
    print("  ✓ Detecta cenário inválido")
    
    # Teste 3: Pipeline completo
    scenario3 = Scenario(
        name="Pipeline Completo",
        parameters={
            "param1": "value1",
            "param2": "value2",
            "param3": "value3",
            "param4": "value4"
        }
    )
    result3 = service.analyze(scenario3)
    assert result3["scenario"] == "Pipeline Completo"
    assert result3["parameter_count"] == 4
    assert result3["status"] == "valid"
    print("  ✓ Pipeline completo funciona")
    
    return True


def test_imports():
    """Testa se todos os imports funcionam"""
    print("\n🧪 Testando imports...")
    
    try:
        from core.models.scenario import Scenario
        print("  ✓ core.models.scenario")
        
        from core.validation.validator import ScenarioValidator
        print("  ✓ core.validation.validator")
        
        from core.engines.evaluator import ScenarioEvaluator
        print("  ✓ core.engines.evaluator")
        
        from services.analysis_service import AnalysisService
        print("  ✓ services.analysis_service")
        
        return True
    except ImportError as e:
        print(f"  ❌ Erro de import: {e}")
        return False


def run_all_tests():
    """Executa todos os testes"""
    print("=" * 60)
    print("CASSANDRA - SUITE DE TESTES")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Scenario Model", test_scenario_model),
        ("Validator", test_validator),
        ("Evaluator", test_evaluator),
        ("Analysis Service", test_analysis_service)
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Erro em {name}: {e}")
            results.append((name, False))
    
    # Resumo
    print("\n" + "=" * 60)
    print("RESUMO")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASSOU" if result else "❌ FALHOU"
        print(f"{name:.<40} {status}")
    
    print("=" * 60)
    print(f"Total: {passed}/{total} testes passaram")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 Todos os testes passaram!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} teste(s) falharam")
        return 1


if __name__ == "__main__":
    sys.exit(run_all_tests())
