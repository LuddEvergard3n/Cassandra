# ui/main_window.py

import tkinter as tk
from . import styles
from services.analysis_service import AnalysisService
from core.models.scenario import Scenario


class MainWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Cassandra")
        self.root.geometry("600x420")
        self.root.minsize(500, 380)
        
        self.analysis_service = AnalysisService()
        
        styles.apply_root_style(self.root)
        self._build_layout()

    def _build_layout(self):
        main_frame = tk.Frame(
            self.root,
            bg=styles.BACKGROUND
        )
        main_frame.pack(
            fill="both",
            expand=True,
            padx=styles.PADDING_LG,
            pady=styles.PADDING_LG
        )

        title = tk.Label(
            main_frame,
            text="Cassandra",
            font=styles.FONT_TITLE,
            fg=styles.TEXT,
            bg=styles.BACKGROUND
        )
        title.pack(anchor="w", pady=(0, styles.PADDING_MD))
        
        # Frame para entrada de dados
        input_frame = tk.Frame(main_frame, bg=styles.BACKGROUND)
        input_frame.pack(fill="x", pady=styles.PADDING_MD)
        
        tk.Label(
            input_frame,
            text="Nome do Cenário:",
            font=styles.FONT_MAIN,
            fg=styles.TEXT,
            bg=styles.BACKGROUND
        ).pack(anchor="w")
        
        self.name_entry = tk.Entry(
            input_frame,
            font=styles.FONT_MAIN,
            bg=styles.PANEL,
            fg=styles.TEXT,
            insertbackground=styles.TEXT
        )
        self.name_entry.pack(fill="x", pady=(4, 0))
        
        tk.Label(
            input_frame,
            text="Parâmetros (formato: key=value, separados por vírgula):",
            font=styles.FONT_MAIN,
            fg=styles.TEXT,
            bg=styles.BACKGROUND
        ).pack(anchor="w", pady=(styles.PADDING_MD, 0))
        
        self.params_entry = tk.Entry(
            input_frame,
            font=styles.FONT_MAIN,
            bg=styles.PANEL,
            fg=styles.TEXT,
            insertbackground=styles.TEXT
        )
        self.params_entry.pack(fill="x", pady=(4, 0))
        
        # Botão de análise
        analyze_btn = tk.Button(
            input_frame,
            text="Analisar Cenário",
            font=styles.FONT_MAIN,
            bg=styles.ACCENT,
            fg=styles.TEXT,
            command=self._analyze_scenario,
            cursor="hand2"
        )
        analyze_btn.pack(pady=(styles.PADDING_MD, 0))
        
        # Frame para resultado
        result_frame = tk.Frame(main_frame, bg=styles.BACKGROUND)
        result_frame.pack(fill="both", expand=True, pady=styles.PADDING_MD)
        
        tk.Label(
            result_frame,
            text="Resultado:",
            font=styles.FONT_MAIN,
            fg=styles.TEXT,
            bg=styles.BACKGROUND
        ).pack(anchor="w")
        
        self.result_text = tk.Text(
            result_frame,
            font=styles.FONT_MONO,
            bg=styles.PANEL,
            fg=styles.TEXT,
            height=10,
            wrap="word"
        )
        self.result_text.pack(fill="both", expand=True, pady=(4, 0))
        
    def _analyze_scenario(self):
        """Analisa o cenário com os dados fornecidos"""
        name = self.name_entry.get().strip()
        params_str = self.params_entry.get().strip()
        
        # Parse dos parâmetros
        params = {}
        if params_str:
            try:
                for pair in params_str.split(','):
                    key, value = pair.split('=')
                    params[key.strip()] = value.strip()
            except ValueError:
                self._show_result("Erro: formato de parâmetros inválido")
                return
        
        # Criar cenário
        scenario = Scenario(name=name, parameters=params)
        
        # Analisar
        result = self.analysis_service.analyze(scenario)
        
        # Mostrar resultado
        self._show_result(self._format_result(result))
        
    def _format_result(self, result: dict) -> str:
        """Formata o resultado para exibição"""
        if "error" in result:
            return f"❌ Erro: {result['error']}"
        
        lines = [
            f"✓ Cenário: {result['scenario']}",
            f"  Parâmetros: {result['parameter_count']}",
            f"  Status: {result['status']}"
        ]
        return "\n".join(lines)
        
    def _show_result(self, text: str):
        """Exibe o resultado na área de texto"""
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, text)
