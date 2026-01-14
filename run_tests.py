#!/usr/bin/env python3
"""
Test runner simples - Executa todos os testes sem pytest
"""

import sys
import traceback

# Importar todos os módulos de teste
from tests.test_all import (
    TestScenario,
    TestScenarioValidator,
    TestScenarioEvaluator,
    TestAnalysisService,
    TestComparisonService,
    TestCustomValidators
)


class SimpleTestRunner:
    """Test runner minimalista"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def run_test_class(self, test_class):
        """Executa todos os métodos de teste de uma classe"""
        class_name = test_class.__name__
        print(f"\n{class_name}")
        print("-" * 60)
        
        # Instanciar classe de teste
        instance = test_class()
        
        # Encontrar métodos de teste
        test_methods = [
            method for method in dir(instance)
            if method.startswith('test_') and callable(getattr(instance, method))
        ]
        
        for method_name in test_methods:
            self.run_test_method(instance, method_name, class_name)
    
    def run_test_method(self, instance, method_name, class_name):
        """Executa um método de teste individual"""
        full_name = f"{class_name}.{method_name}"
        
        try:
            method = getattr(instance, method_name)
            method()
            print(f"  [PASS] {method_name}")
            self.passed += 1
        except AssertionError as e:
            print(f"  [FAIL] {method_name}")
            print(f"         {str(e)}")
            self.failed += 1
            self.errors.append((full_name, str(e)))
        except Exception as e:
            print(f"  [ERROR] {method_name}")
            print(f"          {str(e)}")
            self.failed += 1
            self.errors.append((full_name, str(e)))
    
    def print_summary(self):
        """Imprime resumo dos testes"""
        print("\n" + "=" * 60)
        print("RESUMO DOS TESTES")
        print("=" * 60)
        print(f"Total: {self.passed + self.failed}")
        print(f"Passou: {self.passed}")
        print(f"Falhou: {self.failed}")
        
        if self.errors:
            print("\nErros:")
            for test_name, error in self.errors:
                print(f"  - {test_name}: {error}")
        
        print("=" * 60)
        
        if self.failed == 0:
            print("\nTodos os testes passaram!")
        else:
            print(f"\n{self.failed} teste(s) falharam")


def main():
    print("=" * 60)
    print("CASSANDRA - SUITE DE TESTES")
    print("=" * 60)
    
    runner = SimpleTestRunner()
    
    # Executar todos os testes
    test_classes = [
        TestScenario,
        TestScenarioValidator,
        TestScenarioEvaluator,
        TestAnalysisService,
        TestComparisonService,
        TestCustomValidators
    ]
    
    for test_class in test_classes:
        try:
            runner.run_test_class(test_class)
        except Exception as e:
            print(f"\nErro ao executar {test_class.__name__}: {e}")
            traceback.print_exc()
    
    runner.print_summary()
    
    return 0 if runner.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
