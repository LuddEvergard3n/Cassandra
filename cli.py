#!/usr/bin/env python3
"""
Cassandra CLI - Interface de linha de comando
"""

from core.models.scenario import Scenario
from services.analysis_service import AnalysisService
from services.comparison_service import ComparisonService
from services.report_service import ReportService
from core.validation.custom_validators import (
    CustomValidator,
    min_parameters_rule,
    no_empty_values_rule
)


def print_separator(char="=", length=60):
    print(char * length)


def print_header():
    print_separator()
    print("CASSANDRA - Analytical Uncertainty & Scenario Exploration")
    print_separator()
    print()


def get_scenario_input():
    """Coleta input do usuário para criar um cenário"""
    print("Digite o nome do cenário:")
    name = input("> ").strip()
    
    print("\nDigite os parâmetros (formato: key=value, separados por vírgula)")
    print("Exemplo: temperature=25, humidity=60, pressure=1013")
    params_input = input("> ").strip()
    
    # Parse dos parâmetros
    params = {}
    if params_input:
        for pair in params_input.split(','):
            try:
                key, value = pair.split('=')
                params[key.strip()] = value.strip()
            except ValueError:
                print(f"Aviso: par inválido ignorado: {pair}")
    
    return Scenario(name=name, parameters=params)


def display_scenario(scenario: Scenario):
    """Exibe os detalhes do cenário"""
    print("\n" + "-" * 60)
    print("CENÁRIO CRIADO:")
    print(scenario.describe())
    print("-" * 60)


def display_result(result: dict):
    """Exibe o resultado da análise"""
    print("\n" + "-" * 60)
    print("RESULTADO DA ANÁLISE:")
    
    if "error" in result:
        print(f"[ERRO] {result['error']}")
    else:
        print(f"Cenário: {result['scenario']}")
        
        if "metrics" in result:
            metrics = result["metrics"]
            print(f"  Parâmetros analisados: {metrics.get('parameter_count', 0)}")
            print(f"  Score de completude: {metrics.get('completeness_score', 0):.2f}")
            print(f"  Score de qualidade: {metrics.get('quality_score', 0):.2f}")
            
            if metrics.get("empty_values"):
                print(f"  Valores vazios: {', '.join(metrics['empty_values'])}")
            
            if "type_distribution" in metrics:
                print("  Distribuição de tipos:")
                for type_name, count in metrics["type_distribution"].items():
                    print(f"    - {type_name}: {count}")
        
        print(f"  Status: {result.get('status', 'unknown')}")
        
        if result.get("from_cache"):
            print("  [Resultado do cache]")
    
    print("-" * 60)


def run_demo():
    """Executa uma demonstração com cenários predefinidos"""
    print("\nMODO DEMONSTRAÇÃO\n")
    
    service = AnalysisService()
    
    # Cenário 1: Válido
    print("Exemplo 1: Cenário válido completo")
    scenario1 = Scenario(
        name="Expansão de Mercado",
        parameters={
            "investment": "500000",
            "timeline": "12 months",
            "target_market": "South America",
            "risk_level": "medium"
        }
    )
    display_scenario(scenario1)
    result1 = service.analyze(scenario1)
    display_result(result1)
    
    # Cenário 2: Vazio
    print("\n\nExemplo 2: Cenário vazio")
    scenario2 = Scenario(
        name="Cenário Vazio",
        parameters={}
    )
    display_scenario(scenario2)
    result2 = service.analyze(scenario2)
    display_result(result2)
    
    # Cenário 3: Incompleto
    print("\n\nExemplo 3: Cenário incompleto (valores vazios)")
    scenario3 = Scenario(
        name="Cenário Incompleto",
        parameters={"param1": "value", "param2": "", "param3": "value"}
    )
    display_scenario(scenario3)
    result3 = service.analyze(scenario3)
    display_result(result3)
    
    # Demonstrar cache
    print("\n\nExemplo 4: Cache em ação")
    print("Reanalisando o primeiro cenário (deve vir do cache)...")
    result4 = service.analyze(scenario1)
    display_result(result4)
    
    # Estatísticas
    print("\n\nEstatísticas do sistema:")
    print_separator("-")
    cache_stats = service.get_cache_statistics()
    print(f"Cache: {cache_stats['size']} itens, {cache_stats['usage_percent']:.1f}% uso")
    
    storage_stats = service.get_storage_statistics()
    if storage_stats.get("total_analyses"):
        print(f"Storage: {storage_stats['total_analyses']} análises armazenadas")


def run_interactive():
    """Modo interativo"""
    print("\nMODO INTERATIVO\n")
    
    service = AnalysisService()
    
    while True:
        try:
            scenario = get_scenario_input()
            display_scenario(scenario)
            
            result = service.analyze(scenario)
            display_result(result)
            
            print("\nAnalisar outro cenário? (s/n)")
            choice = input("> ").strip().lower()
            if choice != 's':
                break
                
        except KeyboardInterrupt:
            print("\n\nEncerrando...")
            break
        except Exception as e:
            print(f"\nErro: {e}")


def run_comparison_demo():
    """Demonstra comparação entre cenários"""
    print("\nMODO COMPARAÇÃO\n")
    
    service = ComparisonService()
    
    scenario1 = Scenario(
        name="Cenário A",
        parameters={"x": 1, "y": 2, "z": 3}
    )
    
    scenario2 = Scenario(
        name="Cenário B",
        parameters={"y": 2, "z": 4, "w": 5}
    )
    
    print("Comparando dois cenários:")
    display_scenario(scenario1)
    display_scenario(scenario2)
    
    result = service.compare(scenario1, scenario2)
    
    print("\n" + "-" * 60)
    print("RESULTADO DA COMPARAÇÃO:")
    print(f"Parâmetros comuns: {', '.join(result['parameter_analysis']['common_parameters'])}")
    print(f"Únicos ao primeiro: {', '.join(result['parameter_analysis']['unique_to_first'])}")
    print(f"Únicos ao segundo: {', '.join(result['parameter_analysis']['unique_to_second'])}")
    print(f"Overlap: {result['parameter_analysis']['overlap_ratio']:.2%}")
    print(f"Similaridade estrutural: {result['structural_similarity']:.2%}")
    
    if result['value_differences']:
        print("\nDiferenças de valores:")
        for diff in result['value_differences']:
            print(f"  {diff['parameter']}: {diff['first_value']} vs {diff['second_value']}")
    
    print("-" * 60)


def run_validation_demo():
    """Demonstra validadores customizáveis"""
    print("\nMODO VALIDAÇÃO CUSTOMIZADA\n")
    
    # Configurar validador
    validator = CustomValidator()
    validator.add_rule(min_parameters_rule(2))
    validator.add_rule(no_empty_values_rule(severity="warning"))
    
    # Cenário válido
    scenario1 = Scenario(
        name="Válido",
        parameters={"a": 1, "b": 2, "c": 3}
    )
    
    print("Testando cenário válido:")
    display_scenario(scenario1)
    result1 = validator.validate(scenario1)
    
    print("\n" + "-" * 60)
    print("RESULTADO DA VALIDAÇÃO:")
    print(f"Válido: {result1['valid']}")
    if result1['errors']:
        print(f"Erros: {', '.join(result1['errors'])}")
    if result1['warnings']:
        print(f"Avisos: {', '.join(result1['warnings'])}")
    print("-" * 60)
    
    # Cenário inválido
    scenario2 = Scenario(
        name="Inválido",
        parameters={"a": 1}  # Menos de 2 parâmetros
    )
    
    print("\n\nTestando cenário inválido:")
    display_scenario(scenario2)
    result2 = validator.validate(scenario2)
    
    print("\n" + "-" * 60)
    print("RESULTADO DA VALIDAÇÃO:")
    print(f"Válido: {result2['valid']}")
    if result2['errors']:
        print(f"Erros:")
        for error in result2['errors']:
            print(f"  - {error}")
    print("-" * 60)


def run_report_demo():
    """Demonstra geração de relatórios"""
    print("\nMODO RELATÓRIOS\n")
    
    analysis_service = AnalysisService()
    report_service = ReportService()
    
    scenario = Scenario(
        name="Relatório Teste",
        parameters={"x": 1, "y": 2, "z": 3}
    )
    
    print("Gerando relatório para cenário:")
    display_scenario(scenario)
    
    result = analysis_service.analyze(scenario)
    
    # Salvar em múltiplos formatos
    md_path = report_service.save_report(scenario, result, format="md")
    json_path = report_service.save_report(scenario, result, format="json")
    txt_path = report_service.save_report(scenario, result, format="txt")
    
    print("\n" + "-" * 60)
    print("RELATÓRIOS GERADOS:")
    print(f"Markdown: {md_path}")
    print(f"JSON: {json_path}")
    print(f"Texto: {txt_path}")
    print("-" * 60)
    
    print("\nConteúdo do relatório (texto):")
    print_separator("-")
    print(report_service.generate_text(scenario, result))


def show_statistics():
    """Mostra estatísticas do sistema"""
    print("\nESTATÍSTICAS DO SISTEMA\n")
    
    service = AnalysisService()
    
    cache_stats = service.get_cache_statistics()
    storage_stats = service.get_storage_statistics()
    
    print("Cache:")
    print(f"  Itens: {cache_stats.get('size', 0)}")
    print(f"  Uso: {cache_stats.get('usage_percent', 0):.1f}%")
    
    print("\nStorage:")
    if storage_stats.get("total_analyses"):
        print(f"  Total de análises: {storage_stats['total_analyses']}")
        print(f"  Cenários únicos: {storage_stats['unique_scenarios']}")
        if storage_stats.get("date_range"):
            print(f"  Período: {storage_stats['date_range']['oldest']}")
            print(f"           até {storage_stats['date_range']['newest']}")
    else:
        print("  Nenhuma análise armazenada")


def main():
    print_header()
    
    print("Escolha o modo de operação:")
    print("1. Demonstração básica")
    print("2. Modo interativo")
    print("3. Demonstração de comparação")
    print("4. Demonstração de validação customizada")
    print("5. Demonstração de relatórios")
    print("6. Estatísticas do sistema")
    print("0. Sair")
    
    choice = input("\n> ").strip()
    
    if choice == "1":
        run_demo()
    elif choice == "2":
        run_interactive()
    elif choice == "3":
        run_comparison_demo()
    elif choice == "4":
        run_validation_demo()
    elif choice == "5":
        run_report_demo()
    elif choice == "6":
        show_statistics()
    elif choice == "0":
        print("Até logo!")
        return
    else:
        print("Opção inválida")
        return
    
    print("\nExecução concluída")


if __name__ == "__main__":
    main()
