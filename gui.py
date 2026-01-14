#!/usr/bin/env python3
"""
Cassandra GUI Completa - Interface gráfica avançada
Usa apenas tkinter (biblioteca padrão do Python)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import Optional, List
import json

from core.models.scenario import Scenario
from services.analysis_service import AnalysisService
from services.comparison_service import ComparisonService
from services.report_service import ReportService
from core.validation.custom_validators import (
    CustomValidator,
    min_parameters_rule,
    no_empty_values_rule
)


class CassandraGUI:
    """Interface gráfica completa do Cassandra"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Cassandra - Análise de Cenários")
        self.root.geometry("900x700")
        self.root.configure(bg="#1e1e1e")
        
        # Serviços
        self.analysis_service = AnalysisService()
        self.comparison_service = ComparisonService()
        self.report_service = ReportService()
        
        # Estado
        self.scenarios: List[Scenario] = []
        self.last_result: Optional[dict] = None
        
        # Criar interface
        self._create_widgets()
        self._apply_dark_theme()
    
    def _apply_dark_theme(self):
        """Aplica tema escuro aos widgets"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Cores do tema
        bg = "#1e1e1e"
        fg = "#d4d4d4"
        select_bg = "#569cd6"
        
        style.configure(".", background=bg, foreground=fg)
        style.configure("TNotebook", background=bg, borderwidth=0)
        style.configure("TNotebook.Tab", background="#252526", foreground=fg, padding=[10, 5])
        style.map("TNotebook.Tab", background=[("selected", "#569cd6")], foreground=[("selected", "#ffffff")])
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", background="#569cd6", foreground="#ffffff", borderwidth=0, padding=[10, 5])
        style.map("TButton", background=[("active", "#4a86b8")])
    
    def _create_widgets(self):
        """Cria todos os widgets da interface"""
        # Notebook (abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Abas
        self._create_analysis_tab()
        self._create_comparison_tab()
        self._create_history_tab()
        self._create_statistics_tab()
    
    def _create_analysis_tab(self):
        """Cria aba de análise"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Análise")
        
        # Frame de input
        input_frame = ttk.LabelFrame(frame, text="Novo Cenário", padding=10)
        input_frame.pack(fill="x", padx=10, pady=10)
        
        # Nome
        ttk.Label(input_frame, text="Nome do Cenário:").grid(row=0, column=0, sticky="w", pady=5)
        self.name_entry = tk.Entry(input_frame, bg="#252526", fg="#d4d4d4", insertbackground="#d4d4d4")
        self.name_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        # Parâmetros
        ttk.Label(input_frame, text="Parâmetros (key=value, separados por vírgula):").grid(row=1, column=0, sticky="w", pady=5)
        self.params_entry = tk.Entry(input_frame, bg="#252526", fg="#d4d4d4", insertbackground="#d4d4d4")
        self.params_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        input_frame.columnconfigure(1, weight=1)
        
        # Botões
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Analisar", command=self._analyze_scenario).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Limpar", command=self._clear_analysis_form).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Exemplo", command=self._load_example).pack(side="left", padx=5)
        
        # Frame de resultado
        result_frame = ttk.LabelFrame(frame, text="Resultado", padding=10)
        result_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            bg="#252526",
            fg="#d4d4d4",
            insertbackground="#d4d4d4",
            font=("Consolas", 10),
            wrap="word"
        )
        self.result_text.pack(fill="both", expand=True)
    
    def _create_comparison_tab(self):
        """Cria aba de comparação"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Comparação")
        
        # Seleção de cenários
        select_frame = ttk.LabelFrame(frame, text="Selecionar Cenários", padding=10)
        select_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(select_frame, text="Selecione 2 ou mais cenários para comparar:").pack(anchor="w")
        
        # Lista de cenários
        list_frame = ttk.Frame(select_frame)
        list_frame.pack(fill="x", pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.scenario_listbox = tk.Listbox(
            list_frame,
            selectmode="multiple",
            bg="#252526",
            fg="#d4d4d4",
            selectbackground="#569cd6",
            yscrollcommand=scrollbar.set,
            height=5
        )
        self.scenario_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.scenario_listbox.yview)
        
        # Botões
        btn_frame = ttk.Frame(select_frame)
        btn_frame.pack(pady=5)
        
        ttk.Button(btn_frame, text="Comparar Selecionados", command=self._compare_scenarios).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Atualizar Lista", command=self._update_scenario_list).pack(side="left", padx=5)
        
        # Resultado
        result_frame = ttk.LabelFrame(frame, text="Resultado da Comparação", padding=10)
        result_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.comparison_text = scrolledtext.ScrolledText(
            result_frame,
            bg="#252526",
            fg="#d4d4d4",
            insertbackground="#d4d4d4",
            font=("Consolas", 10),
            wrap="word"
        )
        self.comparison_text.pack(fill="both", expand=True)
    
    def _create_history_tab(self):
        """Cria aba de histórico"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Histórico")
        
        # Controles
        control_frame = ttk.Frame(frame)
        control_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(control_frame, text="Atualizar", command=self._load_history).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Limpar Histórico", command=self._clear_history).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Exportar", command=self._export_history).pack(side="left", padx=5)
        
        # Lista de histórico
        self.history_text = scrolledtext.ScrolledText(
            frame,
            bg="#252526",
            fg="#d4d4d4",
            insertbackground="#d4d4d4",
            font=("Consolas", 9),
            wrap="word"
        )
        self.history_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def _create_statistics_tab(self):
        """Cria aba de estatísticas"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Estatísticas")
        
        # Controles
        control_frame = ttk.Frame(frame)
        control_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(control_frame, text="Atualizar", command=self._load_statistics).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Limpar Cache", command=self._clear_cache).pack(side="left", padx=5)
        
        # Estatísticas
        self.stats_text = scrolledtext.ScrolledText(
            frame,
            bg="#252526",
            fg="#d4d4d4",
            insertbackground="#d4d4d4",
            font=("Consolas", 10),
            wrap="word"
        )
        self.stats_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Carregar estatísticas iniciais
        self._load_statistics()
    
    def _analyze_scenario(self):
        """Analisa o cenário inserido"""
        name = self.name_entry.get().strip()
        params_str = self.params_entry.get().strip()
        
        if not name:
            messagebox.showwarning("Aviso", "Digite um nome para o cenário")
            return
        
        # Parse parâmetros
        params = {}
        if params_str:
            try:
                for pair in params_str.split(','):
                    key, value = pair.split('=')
                    params[key.strip()] = value.strip()
            except ValueError:
                messagebox.showerror("Erro", "Formato de parâmetros inválido. Use: key=value, key2=value2")
                return
        
        # Criar e analisar cenário
        scenario = Scenario(name=name, parameters=params)
        result = self.analysis_service.analyze(scenario)
        
        # Armazenar
        self.scenarios.append(scenario)
        self.last_result = result
        
        # Exibir resultado
        self._display_analysis_result(scenario, result)
        
        # Atualizar lista de comparação
        self._update_scenario_list()
    
    def _display_analysis_result(self, scenario: Scenario, result: dict):
        """Exibe resultado da análise"""
        self.result_text.delete(1.0, tk.END)
        
        output = []
        output.append("=" * 60)
        output.append(f"CENÁRIO: {scenario.name}")
        output.append("=" * 60)
        output.append("")
        
        # Parâmetros
        output.append("PARÂMETROS:")
        for key, value in scenario.parameters.items():
            output.append(f"  {key}: {value}")
        output.append("")
        
        # Resultado
        if "error" in result:
            output.append(f"ERRO: {result['error']}")
        else:
            output.append("MÉTRICAS:")
            metrics = result.get("metrics", {})
            output.append(f"  Parâmetros: {metrics.get('parameter_count', 0)}")
            output.append(f"  Completude: {metrics.get('completeness_score', 0):.2f}")
            output.append(f"  Qualidade: {metrics.get('quality_score', 0):.2f}")
            
            if metrics.get("empty_values"):
                output.append(f"  Valores vazios: {', '.join(metrics['empty_values'])}")
            
            if "type_distribution" in metrics:
                output.append("")
                output.append("TIPOS DE DADOS:")
                for type_name, count in metrics["type_distribution"].items():
                    output.append(f"  {type_name}: {count}")
            
            output.append("")
            output.append(f"STATUS: {result.get('status', 'unknown').upper()}")
            
            if result.get("from_cache"):
                output.append("[Resultado obtido do cache]")
        
        output.append("=" * 60)
        
        self.result_text.insert(1.0, "\n".join(output))
    
    def _compare_scenarios(self):
        """Compara cenários selecionados"""
        selected = self.scenario_listbox.curselection()
        
        if len(selected) < 2:
            messagebox.showwarning("Aviso", "Selecione pelo menos 2 cenários para comparar")
            return
        
        selected_scenarios = [self.scenarios[i] for i in selected]
        
        if len(selected_scenarios) == 2:
            # Comparação de 2 cenários
            result = self.comparison_service.compare(selected_scenarios[0], selected_scenarios[1])
            self._display_comparison_result(result)
        else:
            # Comparação múltipla
            result = self.comparison_service.compare_multiple(selected_scenarios)
            self._display_multiple_comparison_result(result)
    
    def _display_comparison_result(self, result: dict):
        """Exibe resultado de comparação de 2 cenários"""
        self.comparison_text.delete(1.0, tk.END)
        
        output = []
        output.append("=" * 60)
        output.append("COMPARAÇÃO DE CENÁRIOS")
        output.append("=" * 60)
        output.append("")
        output.append(f"Cenário 1: {result['scenarios'][0]}")
        output.append(f"Cenário 2: {result['scenarios'][1]}")
        output.append("")
        
        # Análise de parâmetros
        pa = result['parameter_analysis']
        output.append("ANÁLISE DE PARÂMETROS:")
        output.append(f"  Comuns: {', '.join(pa['common_parameters']) if pa['common_parameters'] else 'nenhum'}")
        output.append(f"  Únicos ao primeiro: {', '.join(pa['unique_to_first']) if pa['unique_to_first'] else 'nenhum'}")
        output.append(f"  Únicos ao segundo: {', '.join(pa['unique_to_second']) if pa['unique_to_second'] else 'nenhum'}")
        output.append(f"  Overlap: {pa['overlap_ratio']:.2%}")
        output.append("")
        
        # Diferenças de valores
        if result['value_differences']:
            output.append("DIFERENÇAS DE VALORES:")
            for diff in result['value_differences']:
                output.append(f"  {diff['parameter']}: {diff['first_value']} vs {diff['second_value']}")
            output.append("")
        
        # Similaridade
        output.append(f"SIMILARIDADE ESTRUTURAL: {result['structural_similarity']:.2%}")
        output.append("=" * 60)
        
        self.comparison_text.insert(1.0, "\n".join(output))
    
    def _display_multiple_comparison_result(self, result: dict):
        """Exibe resultado de comparação múltipla"""
        self.comparison_text.delete(1.0, tk.END)
        
        output = []
        output.append("=" * 60)
        output.append("COMPARAÇÃO MÚLTIPLA DE CENÁRIOS")
        output.append("=" * 60)
        output.append("")
        output.append(f"Total de cenários: {result['scenario_count']}")
        output.append("")
        output.append("CENÁRIOS:")
        for name in result['scenario_names']:
            output.append(f"  - {name}")
        output.append("")
        
        # Análise
        pa = result['parameter_analysis']
        output.append(f"Total de parâmetros únicos: {pa['total_unique_parameters']}")
        output.append(f"Comuns a todos: {', '.join(pa['common_to_all']) if pa['common_to_all'] else 'nenhum'}")
        output.append(f"Score de diversidade: {result['diversity_score']:.2f}")
        output.append("")
        
        # Frequência de parâmetros
        output.append("FREQUÊNCIA DE PARÂMETROS:")
        for param, freq in pa['parameter_frequency'].items():
            output.append(f"  {param}: {freq} cenário(s)")
        
        output.append("=" * 60)
        
        self.comparison_text.insert(1.0, "\n".join(output))
    
    def _load_history(self):
        """Carrega histórico de análises"""
        history = self.analysis_service.get_history(limit=50)
        
        self.history_text.delete(1.0, tk.END)
        
        if not history:
            self.history_text.insert(1.0, "Nenhuma análise no histórico")
            return
        
        output = []
        for i, item in enumerate(history, 1):
            output.append(f"[{i}] {item['timestamp']}")
            output.append(f"Cenário: {item['scenario']['name']}")
            output.append(f"Parâmetros: {len(item['scenario']['parameters'])}")
            output.append(f"Status: {item['result'].get('status', 'unknown')}")
            output.append("-" * 60)
        
        self.history_text.insert(1.0, "\n".join(output))
    
    def _load_statistics(self):
        """Carrega estatísticas do sistema"""
        cache_stats = self.analysis_service.get_cache_statistics()
        storage_stats = self.analysis_service.get_storage_statistics()
        
        self.stats_text.delete(1.0, tk.END)
        
        output = []
        output.append("=" * 60)
        output.append("ESTATÍSTICAS DO SISTEMA")
        output.append("=" * 60)
        output.append("")
        
        # Cache
        output.append("CACHE:")
        if cache_stats.get("enabled"):
            output.append(f"  Itens: {cache_stats.get('size', 0)}")
            output.append(f"  Uso: {cache_stats.get('usage_percent', 0):.1f}%")
            if cache_stats.get('total_accesses'):
                output.append(f"  Total de acessos: {cache_stats['total_accesses']}")
                output.append(f"  Média de acessos: {cache_stats['average_accesses']:.1f}")
        else:
            output.append("  Desabilitado")
        
        output.append("")
        
        # Storage
        output.append("STORAGE:")
        if storage_stats.get("enabled"):
            if storage_stats.get("total_analyses"):
                output.append(f"  Total de análises: {storage_stats['total_analyses']}")
                output.append(f"  Cenários únicos: {storage_stats['unique_scenarios']}")
                if storage_stats.get("date_range"):
                    output.append(f"  Período:")
                    output.append(f"    De: {storage_stats['date_range']['oldest']}")
                    output.append(f"    Até: {storage_stats['date_range']['newest']}")
                output.append("")
                output.append("  Cenários:")
                for scenario in storage_stats.get('scenarios', []):
                    output.append(f"    - {scenario}")
            else:
                output.append("  Nenhuma análise armazenada")
        else:
            output.append("  Desabilitado")
        
        output.append("")
        output.append("=" * 60)
        
        self.stats_text.insert(1.0, "\n".join(output))
    
    def _update_scenario_list(self):
        """Atualiza lista de cenários para comparação"""
        self.scenario_listbox.delete(0, tk.END)
        for scenario in self.scenarios:
            self.scenario_listbox.insert(tk.END, f"{scenario.name} ({len(scenario.parameters)} params)")
    
    def _clear_analysis_form(self):
        """Limpa formulário de análise"""
        self.name_entry.delete(0, tk.END)
        self.params_entry.delete(0, tk.END)
        self.result_text.delete(1.0, tk.END)
    
    def _load_example(self):
        """Carrega exemplo no formulário"""
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, "Expansão Regional")
        
        self.params_entry.delete(0, tk.END)
        self.params_entry.insert(0, "budget=500000, region=South America, timeline=12months")
    
    def _clear_cache(self):
        """Limpa cache"""
        self.analysis_service.clear_cache()
        messagebox.showinfo("Sucesso", "Cache limpo com sucesso")
        self._load_statistics()
    
    def _clear_history(self):
        """Limpa histórico"""
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja limpar todo o histórico?"):
            count = self.analysis_service.clear_storage()
            messagebox.showinfo("Sucesso", f"{count} registro(s) removido(s)")
            self._load_history()
            self._load_statistics()
    
    def _export_history(self):
        """Exporta histórico"""
        history = self.analysis_service.get_history()
        
        if not history:
            messagebox.showwarning("Aviso", "Nenhum histórico para exportar")
            return
        
        try:
            with open("history_export.json", "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("Sucesso", "Histórico exportado para history_export.json")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao exportar: {e}")
    
    def run(self):
        """Inicia a interface"""
        self.root.mainloop()


def main():
    app = CassandraGUI()
    app.run()


if __name__ == "__main__":
    main()
