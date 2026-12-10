# Pipeline de dados: vendas de e-commerce

Projeto final da disciplina **Linguagens de Programação para Engenharia de Dados**
(Pós-graduação em Engenharia de Dados, UNIFOR, Prof. Ms. Alex Lima).

Pipeline ETL em Python que gera uma base sintética de pedidos e clientes com
**Faker** e a processa em três etapas encadeadas:

```
data/raw/ (clientes.json + pedidos.csv)
    └─ Extrair ──► data/input.csv
                     └─ Transformar ──► data/stage.csv (+ data/rejeitados.csv)
                                          └─ Carregar ──► data/output.csv
```

Cada execução registra o status e o tempo de cada tarefa em `logs/execucao.log`.

## Estrutura do projeto

```
aula_04_projeto_final/
├── src/
│   ├── main.py              # Executável principal
│   ├── config.py            # Caminhos e parâmetros
│   ├── excecoes.py          # Hierarquia de exceções da pipeline
│   ├── task.py              # Classe base abstrata Task
│   ├── pipeline.py          # Classe Pipeline (orquestra as tarefas)
│   ├── gerar_dados.py       # Geração dos dados sintéticos (Faker)
│   ├── tasks/
│   │   ├── extrair.py       # Tarefa: Extração
│   │   ├── transformar.py   # Tarefa: Transformação
│   │   └── carregar.py      # Tarefa: Carga
│   ├── utils/
│   │   ├── logger.py        # Configuração do log + decorator de execução
│   │   └── arquivos.py      # Leitores CSV/JSON (Strategy + Factory)
│   └── validadores/         # Pacote de validadores de campos
├── data/
│   ├── raw/                 # Fontes brutas: clientes.json e pedidos.csv
│   ├── input.csv            # Saída da extração
│   ├── stage.csv            # Saída da transformação (dados limpos)
│   ├── rejeitados.csv       # Registros descartados e o motivo
│   └── output.csv           # Saída da carga (camada analítica)
├── logs/
│   └── execucao.log         # Log de execuções da pipeline
├── tests/                   # Testes automatizados (pytest)
├── .pre-commit-config.yaml  # Hooks: Ruff (lint e formatação) + pytest
├── pyproject.toml           # Empacotamento e configuração de ferramentas
├── requirements.txt
└── README.md
```

## Como executar

Pré-requisito: Python 3.10 ou superior.

```powershell
# 1. Clonar o repositório e entrar na pasta
git clone https://github.com/CaioCasteloB/python_data_pipeline.git
cd python_data_pipeline

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\Activate.ps1          # Linux/macOS: source .venv/bin/activate

# 3. Instalar as dependências
python -m pip install -r requirements.txt

# 4. (Opcional) Gerar novamente os dados sintéticos
python src/gerar_dados.py

# 5. Executar a pipeline
python src/main.py
```

Os dados brutos já estão versionados em `data/raw/`. O passo 4 recria os
mesmos arquivos, pois a geração usa uma semente fixa (`SEMENTE = 42` em `config.py`).

### Saída esperada no terminal

```
Executando tarefa: Extrair
Tarefa Extrair finalizada com sucesso.

Executando tarefa: Transformar
Tarefa Transformar finalizada com sucesso.

Executando tarefa: Carregar
Tarefa Carregar finalizada com sucesso.
```

### Conteúdo do arquivo de log

```
[2026-12-10 20:25:31] Extrair: OK - 0.096s
[2026-12-10 20:25:31] Transformar: OK - 0.172s
[2026-12-10 20:25:31] Carregar: OK - 0.044s
```

Se uma tarefa falhar, o log registra `FALHA` com a mensagem de erro e as
tarefas seguintes não são executadas.

## Dados

A base é sintética, gerada com `Faker("pt_BR")` em dois formatos:

| Fonte | Formato | Registros | Campos |
|---|---|---:|---|
| `clientes.json` | JSON | 2.020 | id_cliente, nome, email, cpf, cidade, uf, data_cadastro |
| `pedidos.csv` | CSV | 12.120 | id_pedido, id_cliente, data_pedido, produto, categoria, quantidade, preco_unitario, status |
| **Total** | | **14.140** | mínimo exigido: 10.000 |

Para que a transformação tenha o que tratar, o gerador insere problemas de
qualidade de propósito: e-mails sem `@`, nomes com espaços e em caixa alta, UF
em minúsculas, datas em `DD/MM/AAAA`, preços em `R$ 1.234,56`, quantidades
vazias ou não positivas, pedidos de clientes inexistentes e registros duplicados.

## Etapas

**Extrair**: lê as duas fontes por meio da `FabricaLeitores`, que escolhe o
leitor pela extensão do arquivo. Em seguida, confere as colunas obrigatórias e
o volume mínimo de 10.000 registros e consolida os pedidos com os dados do
cliente em `input.csv`, ainda sem limpeza.

**Transformar**: aplica as seguintes regras:
- padroniza nomes, e-mails, UF e status;
- converte datas para ISO e preços para número;
- mascara o CPF (`***.***.***-00`);
- calcula `valor_total` e `ano_mes`;
- remove duplicatas;
- valida cada registro com o pacote `validadores`.

Registros válidos vão para `stage.csv`. Os inválidos vão para `rejeitados.csv`,
com o motivo da rejeição.

**Carregar**: considera apenas os pedidos aprovados e calcula, por mês, UF e
categoria, a quantidade de pedidos, os itens vendidos, a receita total e o
ticket médio. O resultado vai para `output.csv`.

## Conceitos aplicados

| Conceito | Onde |
|---|---|
| Classe abstrata (`ABC`, `@abstractmethod`) | `Task`, `Leitor`, `Validador` |
| Herança e polimorfismo | `Extrair`/`Transformar`/`Carregar` herdam de `Task` e implementam `executar()` |
| Composição | `Pipeline` contém e orquestra uma lista de `Task` |
| Hierarquia de exceções | `ErroPipeline` → `ErroExtracao`, `ErroTransformacao`, `ErroCarga` |
| Decorator | `@registrar_execucao` mede o tempo, imprime o status e grava o log |
| Strategy | `LeitorCSV` e `LeitorJSON` com a mesma interface `ler()` |
| Factory | `FabricaLeitores.criar(caminho)` |
| Pacotes e módulos | `tasks`, `utils` e `validadores` com `__init__.py` e `__all__`; projeto instalável via `pyproject.toml` |
| Logging em arquivo | `logging.basicConfig` em `utils/logger.py` |
| Regex | Conversão de datas e preços, máscara de CPF, validação de e-mail |

## Testes e qualidade de código

```powershell
python -m pytest -q          # testes unitários e de integração
python -m ruff check .       # lint
python -m ruff format .      # formatação
pre-commit install           # ativa os hooks antes de cada commit
pre-commit run --all-files
```

O projeto também pode ser instalado como pacote em modo editável:

```powershell
python -m pip install -e .
```
