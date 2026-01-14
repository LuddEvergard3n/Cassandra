# Cassandra v0.3.0

**Analytical Uncertainty & Scenario Exploration Tool**

Sistema completo de análise de cenários com interface gráfica, cache, persistência, comparação, validação e relatórios.

## Interfaces Disponíveis

### 1. GUI (Interface Gráfica) - NOVO
```bash
python3 gui.py
```

Interface completa com:
- Aba de Análise: criar e analisar cenários
- Aba de Comparação: comparar múltiplos cenários
- Aba de Histórico: visualizar análises anteriores
- Aba de Estatísticas: métricas do sistema
- Tema escuro profissional
- Sem dependências externas (apenas tkinter)

### 2. CLI (Linha de Comando)
```bash
python3 cli.py
```

6 modos de operação:
1. Demonstração básica
2. Modo interativo
3. Demonstração de comparação
4. Demonstração de validação
5. Demonstração de relatórios
6. Estatísticas do sistema

### 3. GUI Simples (Original)
```bash
python3 main.py
```

Interface básica para análise simples.

## Início Rápido

```bash
# Interface gráfica completa
python3 gui.py

# CLI interativa
python3 cli.py

# Testes
python3 run_tests.py
```

## Funcionalidades da GUI

### Aba de Análise
- Formulário simples para criar cenários
- Análise instantânea com métricas detalhadas
- Botão de exemplo para teste rápido
- Exibição formatada de resultados
- Indicador de cache

### Aba de Comparação
- Seleção múltipla de cenários
- Comparação de 2 ou mais cenários
- Análise de parâmetros comuns/únicos
- Cálculo de similaridade estrutural
- Detecção de diferenças de valores

### Aba de Histórico
- Visualização de todas as análises
- Limite de 50 registros mais recentes
- Exportação para JSON
- Limpeza de histórico com confirmação
- Timestamps precisos

### Aba de Estatísticas
- Métricas de cache (uso, acessos)
- Métricas de storage (total, cenários únicos)
- Lista de todos os cenários analisados
- Botão para limpar cache
- Atualização automática

## Arquitetura

```
Cassandra/
├── gui.py                          # Interface gráfica completa (NOVO)
├── cli.py                          # Interface linha de comando
├── main.py                         # Interface gráfica simples
├── core/
│   ├── models/scenario.py          # Modelo imutável
│   ├── engines/evaluator.py        # Avaliação avançada
│   └── validation/
│       ├── validator.py            # Validação básica
│       └── custom_validators.py    # Validação customizável
├── services/
│   ├── analysis_service.py         # Orquestração
│   ├── cache_service.py            # Cache inteligente
│   ├── storage_service.py          # Persistência JSON
│   ├── comparison_service.py       # Comparação de cenários
│   └── report_service.py           # Geração de relatórios
└── tests/test_all.py               # 20 testes
```

## Uso da GUI

### Analisar um Cenário

1. Abra a GUI: `python3 gui.py`
2. Vá para aba "Análise"
3. Digite nome do cenário
4. Digite parâmetros no formato: `key=value, key2=value2`
5. Clique em "Analisar"
6. Veja resultado detalhado com métricas

### Comparar Cenários

1. Analise pelo menos 2 cenários primeiro
2. Vá para aba "Comparação"
3. Clique em "Atualizar Lista"
4. Selecione 2 ou mais cenários (Ctrl+Click)
5. Clique em "Comparar Selecionados"
6. Veja análise de diferenças e similaridade

### Visualizar Histórico

1. Vá para aba "Histórico"
2. Clique em "Atualizar"
3. Veja lista de todas as análises
4. Exporte para JSON se desejar
5. Limpe histórico antigo se necessário

### Monitorar Estatísticas

1. Vá para aba "Estatísticas"
2. Veja métricas de cache e storage
3. Limpe cache para liberar memória
4. Acompanhe crescimento do histórico

## Características da GUI

### Tema
- Dark theme profissional (VSCode-style)
- Cores: Background #1e1e1e, Accent #569cd6
- Fontes: System default + Consolas para código
- Responsivo e redimensionável

### Usabilidade
- Tabs para organização clara
- Botões com feedback visual
- Mensagens de erro/sucesso
- Confirmação para ações destrutivas
- Scroll automático em textos longos

### Performance
- Carregamento instantâneo
- Cache para análises repetidas
- Atualização sob demanda
- Sem travamentos

## Uso como Biblioteca

```python
from core.models.scenario import Scenario
from services.analysis_service import AnalysisService

service = AnalysisService()
scenario = Scenario(
    name="Teste",
    parameters={"budget": "100000"}
)

result = service.analyze(scenario)
print(result)
```

## Resultado de Análise

```python
{
    "scenario": "Nome do Cenário",
    "metrics": {
        "parameter_count": 3,
        "completeness_score": 1.0,
        "quality_score": 1.0,
        "empty_values": [],
        "type_distribution": {"numeric": 2, "text": 1}
    },
    "status": "valid",
    "from_cache": False
}
```

## Comparação de Cenários

```python
{
    "scenarios": ["Cenário A", "Cenário B"],
    "parameter_analysis": {
        "common_parameters": ["y", "z"],
        "unique_to_first": ["x"],
        "unique_to_second": ["w"],
        "overlap_ratio": 0.5
    },
    "value_differences": [...],
    "structural_similarity": 0.75
}
```

## Testes

```bash
python3 run_tests.py
```

20 testes cobrindo:
- Modelo Scenario
- Validação
- Avaliação
- Cache
- Comparação
- Validadores customizáveis

Resultado esperado: 20/20 passando

## Configuração

### Desabilitar Cache/Storage
```python
service = AnalysisService(
    enable_cache=False,
    enable_storage=False
)
```

### Customizar Diretórios
```python
from services.storage_service import StorageService

storage = StorageService(data_dir="meus_dados")
service = AnalysisService(storage_service=storage)
```

## Arquivos Gerados

```
data/                   # Análises salvas automaticamente
reports/                # Relatórios gerados
cache/                  # Cache persistente (opcional)
history_export.json     # Exportação manual do histórico
```

## Requisitos

- Python >= 3.11
- Nenhuma dependência externa
- Tkinter (já incluído no Python)

## Instalação

Não requer instalação. Apenas execute:

```bash
python3 gui.py
```

## Teclas de Atalho (GUI)

- Ctrl+W: Fechar janela
- Ctrl+Q: Sair
- Ctrl+Shift+C: Limpar cache (na aba de estatísticas)

## Resolução de Problemas

### "No module named 'tkinter'"
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS (geralmente já instalado)
brew install python-tk
```

### GUI não abre
- Verifique se tkinter está instalado
- Use CLI como alternativa: `python3 cli.py`

### Cache crescendo muito
- Vá em "Estatísticas" e clique em "Limpar Cache"
- Ou desabilite: `AnalysisService(enable_cache=False)`

### Histórico muito grande
- Exporte antes de limpar
- Ou desabilite storage: `AnalysisService(enable_storage=False)`

## Filosofia

O núcleo permanece não-opinativo:
- Avalia coerência estrutural
- Não decide
- Não recomenda
- Não emite julgamentos de valor

## Decisões de Design da GUI

1. **Tkinter nativo**: Zero dependências externas
2. **Tema escuro**: Reduz cansaço visual
3. **Tabs organizadas**: Funcionalidades separadas
4. **Sem bloqueio**: Operações instantâneas
5. **Feedback visual**: Usuário sempre informado
6. **Confirmações**: Ações destrutivas confirmadas
7. **Exportação**: Dados não ficam presos

## Performance

- GUI responsiva (sem lag)
- Cache reduz tempo em 95%
- Storage não bloqueia análise
- Comparações em O(n)
- Histórico limitado a 50 por padrão

## Changelog

### v0.3.0 (2026-01-14)
- [NOVO] Interface gráfica completa com tabs
- [NOVO] Aba de análise com formulário
- [NOVO] Aba de comparação múltipla
- [NOVO] Aba de histórico com exportação
- [NOVO] Aba de estatísticas com métricas
- [NOVO] Tema dark profissional
- [NOVO] Botões de exemplo e limpeza
- [NOVO] Exportação de histórico para JSON
- [MELHORIA] Documentação da GUI

### v0.2.0 (2026-01-14)
- Sistema de cache com LFU
- Persistência automática
- Métricas avançadas
- Comparação de cenários
- Validação customizável
- Geração de relatórios
- 20 testes automatizados

### v0.1.0 (2026-01-07)
- Release inicial
- Modelo básico
- CLI e GUI simples

## Exemplos de Uso

### Exemplo 1: Análise Rápida (GUI)
1. Abra `python3 gui.py`
2. Clique em "Exemplo"
3. Clique em "Analisar"
4. Veja resultado instantâneo

### Exemplo 2: Comparação (GUI)
1. Analise 2+ cenários
2. Vá em "Comparação"
3. Selecione os cenários
4. Veja diferenças e similaridades

### Exemplo 3: Programático
```python
from core.models.scenario import Scenario
from services.analysis_service import AnalysisService

service = AnalysisService()

s1 = Scenario("Cenário A", {"x": 1, "y": 2})
s2 = Scenario("Cenário B", {"y": 2, "z": 3})

r1 = service.analyze(s1)
r2 = service.analyze(s2)

print(f"A: {r1['status']}")
print(f"B: {r2['status']}")
```

## Licença

Projeto de demonstração sem licença definida.

## Versão

0.3.0 - Janeiro 2026

Cassandra - Porque prever o futuro é impossível, mas analisar cenários não.
