"""Configurações gerais do projeto: caminhos de arquivos e parâmetros."""

import os

# Raiz do projeto (pasta acima de src/), calculada a partir deste arquivo
RAIZ_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DIR_DATA = os.path.join(RAIZ_PROJETO, "data")
DIR_RAW = os.path.join(DIR_DATA, "raw")
DIR_LOGS = os.path.join(RAIZ_PROJETO, "logs")

# Fontes de dados brutos (extração)
ARQ_CLIENTES = os.path.join(DIR_RAW, "clientes.json")
ARQ_PEDIDOS = os.path.join(DIR_RAW, "pedidos.csv")

# Camadas da pipeline
ARQ_INPUT = os.path.join(DIR_DATA, "input.csv")
ARQ_STAGE = os.path.join(DIR_DATA, "stage.csv")
ARQ_REJEITADOS = os.path.join(DIR_DATA, "rejeitados.csv")
ARQ_OUTPUT = os.path.join(DIR_DATA, "output.csv")

ARQ_LOG = os.path.join(DIR_LOGS, "execucao.log")

# Regras do projeto
MIN_REGISTROS_EXTRACAO = 10_000

# Parâmetros da geração de dados sintéticos
QTD_CLIENTES = 2_000
QTD_PEDIDOS = 12_000
SEMENTE = 42
