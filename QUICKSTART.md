# 🚀 Guia Rápido - Cassandra

## ⚡ Início Rápido (30 segundos)

```bash
# 1. Entre no diretório
cd Cassandra

# 2. Rode a versão CLI
python3 cli.py

# 3. Escolha opção 1 para ver demonstração
```

## 🧪 Validar Instalação

```bash
# Executar suite de testes
python3 test_validation.py

# Se tudo passar: ✅ Sistema funcionando
```

## 📱 Opções de Interface

### CLI (Sempre Funciona)
```bash
python3 cli.py
```
**Vantagens:**
- Não requer dependências extras
- Funciona em qualquer ambiente
- Modo demonstração + interativo

### GUI (Requer Tkinter)
```bash
# Instalar tkinter primeiro:
sudo apt-get install python3-tk   # Ubuntu/Debian
sudo dnf install python3-tkinter   # Fedora
brew install python-tk             # macOS

# Executar:
python3 main.py
```
**Vantagens:**
- Interface visual amigável
- Tema dark profissional
- Formulários estruturados

## 🎯 Uso Básico

### Como Biblioteca Python

```python
from core.models.scenario import Scenario
from services.analysis_service import AnalysisService

service = AnalysisService()

scenario = Scenario(
    name="Meu Cenário",
    parameters={"param1": "valor1", "param2": "valor2"}
)

result = service.analyze(scenario)
print(result)
```

### Via CLI Interativa

```
$ python3 cli.py
> 2  # Modo interativo

Nome do cenário: Expansão Regional
Parâmetros: budget=100000, region=South, timeline=6months

# Sistema exibe análise automaticamente
```

## 🔧 Solução de Problemas

### Erro: "No module named 'tkinter'"
**Solução:**
```bash
# Use a versão CLI em vez da GUI
python3 cli.py
```

### ImportError nos módulos
**Solução:**
```bash
# Verifique que está no diretório correto
cd Cassandra
pwd  # Deve mostrar .../Cassandra

# Execute com python3
python3 cli.py
```

### "Invalid scenario"
**Causa:** Nome vazio ou formato incorreto

**Solução:**
- Certifique-se que o nome não está vazio
- Use formato correto: `key=value, key2=value2`

## 📊 Exemplos Rápidos

### Exemplo 1: Cenário Simples
```
Nome: Teste Básico
Parâmetros: temperature=25

Resultado:
✓ Cenário: Teste Básico
  Parâmetros: 1
  Status: valid
```

### Exemplo 2: Múltiplos Parâmetros
```
Nome: Análise Completa
Parâmetros: temp=25, humidity=60, pressure=1013, wind=15

Resultado:
✓ Cenário: Análise Completa
  Parâmetros: 4
  Status: valid
```

### Exemplo 3: Cenário Vazio
```
Nome: Teste Vazio
Parâmetros: [deixe vazio]

Resultado:
✓ Cenário: Teste Vazio
  Parâmetros: 0
  Status: empty
```

## 📝 Estrutura de Parâmetros

**Formato correto:**
```
key1=value1, key2=value2, key3=value3
```

**Exemplos válidos:**
```
nome=João, idade=30
temperature=25.5, pressure=1013
country=Brazil, city=São Paulo, population=12000000
```

**Exemplos inválidos:**
```
nome:João        # Usar = não :
nome João        # Falta =
nome=           # Valor vazio
```

## 🎓 Conceitos-Chave

1. **Cenário**: Nome + Parâmetros (dict de chave-valor)
2. **Validação**: Verifica estrutura mínima (nome não vazio)
3. **Avaliação**: Analisa coerência sem opinar
4. **Resultado**: Métricas objetivas (count, status)

## 💡 Dicas

1. **Use CLI para testes rápidos** - Não precisa instalar nada extra
2. **Mode demo primeiro** - Veja exemplos antes de criar os seus
3. **Formato dos parâmetros** - Sempre `chave=valor` separado por vírgulas
4. **Testes automatizados** - Execute `test_validation.py` para validar

## 🆘 Precisa de Ajuda?

1. Leia o README.md completo
2. Execute `python3 test_validation.py` para diagnóstico
3. Veja exemplos no modo demonstração da CLI

## 🎯 Próximos Passos

Após rodar com sucesso:

1. Experimente criar seus próprios cenários
2. Integre como biblioteca em seu código
3. Estenda o `ScenarioEvaluator` com suas métricas
4. Adicione novos validadores conforme necessário

---

**Versão:** 0.1.0  
**Requer:** Python >= 3.11  
**Documentação completa:** README.md
