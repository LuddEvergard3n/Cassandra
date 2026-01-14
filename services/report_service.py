"""
Serviço de geração de relatórios.
Suporta múltiplos formatos de exportação.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
from core.models.scenario import Scenario


class ReportService:
    """Gera relatórios de análises em diferentes formatos"""
    
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(exist_ok=True)
    
    def generate_markdown(self, scenario: Scenario, result: dict) -> str:
        """
        Gera relatório em formato Markdown.
        
        Returns:
            String com conteúdo Markdown
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        md_lines = [
            f"# Relatório de Análise - {scenario.name}",
            "",
            f"**Data:** {timestamp}",
            "",
            "## Cenário",
            "",
            scenario.describe(),
            "",
            "## Resultado da Análise",
            ""
        ]
        
        if "error" in result:
            md_lines.append(f"**Erro:** {result['error']}")
        else:
            # Métricas básicas
            if "metrics" in result:
                md_lines.append("### Métricas")
                md_lines.append("")
                metrics = result["metrics"]
                
                md_lines.append(f"- **Parâmetros analisados:** {metrics.get('parameter_count', 0)}")
                
                if "completeness_score" in metrics:
                    md_lines.append(f"- **Score de completude:** {metrics['completeness_score']:.2f}")
                
                if "quality_score" in metrics:
                    md_lines.append(f"- **Score de qualidade:** {metrics['quality_score']:.2f}")
                
                if metrics.get("empty_values"):
                    md_lines.append(f"- **Valores vazios:** {', '.join(metrics['empty_values'])}")
                
                if "type_distribution" in metrics:
                    md_lines.append("")
                    md_lines.append("### Distribuição de Tipos")
                    md_lines.append("")
                    for type_name, count in metrics["type_distribution"].items():
                        md_lines.append(f"- {type_name}: {count}")
                
                md_lines.append("")
            
            md_lines.append(f"**Status:** {result.get('status', 'unknown')}")
        
        return "\n".join(md_lines)
    
    def generate_json(self, scenario: Scenario, result: dict) -> str:
        """
        Gera relatório em formato JSON.
        
        Returns:
            String JSON formatada
        """
        report = {
            "timestamp": datetime.now().isoformat(),
            "scenario": {
                "name": scenario.name,
                "parameters": scenario.parameters
            },
            "result": result
        }
        
        return json.dumps(report, indent=2, ensure_ascii=False)
    
    def generate_text(self, scenario: Scenario, result: dict) -> str:
        """
        Gera relatório em formato texto simples.
        
        Returns:
            String de texto formatado
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        lines = [
            "=" * 60,
            f"RELATÓRIO DE ANÁLISE - {scenario.name}",
            "=" * 60,
            f"Data: {timestamp}",
            "",
            "CENÁRIO",
            "-" * 60,
            scenario.describe(),
            "",
            "RESULTADO DA ANÁLISE",
            "-" * 60
        ]
        
        if "error" in result:
            lines.append(f"Erro: {result['error']}")
        else:
            if "metrics" in result:
                metrics = result["metrics"]
                lines.append(f"Parâmetros analisados: {metrics.get('parameter_count', 0)}")
                
                if "completeness_score" in metrics:
                    lines.append(f"Score de completude: {metrics['completeness_score']:.2f}")
                
                if "quality_score" in metrics:
                    lines.append(f"Score de qualidade: {metrics['quality_score']:.2f}")
                
                if metrics.get("empty_values"):
                    lines.append(f"Valores vazios: {', '.join(metrics['empty_values'])}")
                
                if "type_distribution" in metrics:
                    lines.append("")
                    lines.append("Distribuição de tipos:")
                    for type_name, count in metrics["type_distribution"].items():
                        lines.append(f"  - {type_name}: {count}")
            
            lines.append(f"Status: {result.get('status', 'unknown')}")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def save_report(
        self, 
        scenario: Scenario, 
        result: dict, 
        format: str = "md",
        filename: Optional[str] = None
    ) -> str:
        """
        Salva relatório em arquivo.
        
        Args:
            scenario: Cenário analisado
            result: Resultado da análise
            format: Formato do arquivo ('md', 'json', 'txt')
            filename: Nome customizado (opcional)
        
        Returns:
            Caminho do arquivo criado
        """
        # Gera nome de arquivo se não fornecido
        if not filename:
            safe_name = scenario.name.replace(' ', '_').replace('/', '_')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"report_{safe_name}_{timestamp}"
        
        # Gera conteúdo baseado no formato
        if format == "md":
            content = self.generate_markdown(scenario, result)
            extension = ".md"
        elif format == "json":
            content = self.generate_json(scenario, result)
            extension = ".json"
        elif format == "txt":
            content = self.generate_text(scenario, result)
            extension = ".txt"
        else:
            raise ValueError(f"Formato não suportado: {format}")
        
        # Salva arquivo
        filepath = self.reports_dir / (filename + extension)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(filepath)
    
    def generate_comparison_report(
        self, 
        comparison_result: dict,
        format: str = "md"
    ) -> str:
        """
        Gera relatório de comparação entre cenários.
        
        Args:
            comparison_result: Resultado de ComparisonService.compare()
            format: Formato desejado ('md', 'json', 'txt')
        
        Returns:
            String com conteúdo do relatório
        """
        if format == "json":
            return json.dumps(comparison_result, indent=2, ensure_ascii=False)
        
        elif format == "md":
            lines = [
                "# Relatório de Comparação",
                "",
                f"**Data:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "",
                "## Cenários Comparados",
                ""
            ]
            
            for name in comparison_result.get("scenarios", []):
                lines.append(f"- {name}")
            
            lines.append("")
            lines.append("## Análise de Parâmetros")
            lines.append("")
            
            param_analysis = comparison_result.get("parameter_analysis", {})
            
            common = param_analysis.get("common_parameters", [])
            if common:
                lines.append(f"**Parâmetros comuns:** {', '.join(common)}")
            
            unique_first = param_analysis.get("unique_to_first", [])
            if unique_first:
                lines.append(f"**Únicos ao primeiro:** {', '.join(unique_first)}")
            
            unique_second = param_analysis.get("unique_to_second", [])
            if unique_second:
                lines.append(f"**Únicos ao segundo:** {', '.join(unique_second)}")
            
            overlap = param_analysis.get("overlap_ratio", 0)
            lines.append(f"**Taxa de sobreposição:** {overlap:.2%}")
            
            lines.append("")
            lines.append("## Diferenças de Valores")
            lines.append("")
            
            diffs = comparison_result.get("value_differences", [])
            if diffs:
                for diff in diffs:
                    param = diff["parameter"]
                    val1 = diff["first_value"]
                    val2 = diff["second_value"]
                    lines.append(f"- **{param}:** {val1} vs {val2}")
            else:
                lines.append("Nenhuma diferença de valores detectada.")
            
            lines.append("")
            similarity = comparison_result.get("structural_similarity", 0)
            lines.append(f"**Similaridade estrutural:** {similarity:.2%}")
            
            return "\n".join(lines)
        
        else:  # txt
            lines = [
                "=" * 60,
                "RELATÓRIO DE COMPARAÇÃO",
                "=" * 60,
                f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "",
                "CENÁRIOS COMPARADOS",
                "-" * 60
            ]
            
            for name in comparison_result.get("scenarios", []):
                lines.append(f"  {name}")
            
            lines.append("")
            lines.append("ANÁLISE DE PARÂMETROS")
            lines.append("-" * 60)
            
            param_analysis = comparison_result.get("parameter_analysis", {})
            
            common = param_analysis.get("common_parameters", [])
            if common:
                lines.append(f"Parâmetros comuns: {', '.join(common)}")
            
            overlap = param_analysis.get("overlap_ratio", 0)
            lines.append(f"Taxa de sobreposição: {overlap:.2%}")
            
            lines.append("")
            similarity = comparison_result.get("structural_similarity", 0)
            lines.append(f"Similaridade estrutural: {similarity:.2%}")
            lines.append("=" * 60)
            
            return "\n".join(lines)
    
    def list_reports(self) -> list:
        """Lista todos os relatórios salvos"""
        reports = []
        
        for filepath in sorted(self.reports_dir.glob("report_*")):
            reports.append({
                "filename": filepath.name,
                "path": str(filepath),
                "size": filepath.stat().st_size,
                "modified": datetime.fromtimestamp(filepath.stat().st_mtime).isoformat()
            })
        
        return reports
