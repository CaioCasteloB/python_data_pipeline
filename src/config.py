import os
import random

RAIZ_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DIR_DATA = os.path.join(RAIZ_PROJETO, "data")
DIR_RAW = os.path.join(DIR_DATA, "raw")
DIR_LOGS = os.path.join(RAIZ_PROJETO, "logs")

ARQ_CLIENTES = os.path.join(DIR_RAW, "clientes.json")
ARQ_PEDIDOS = os.path.join(DIR_RAW, "pedidos.csv")

ARQ_INPUT = os.path.join(DIR_DATA, "input.csv")
ARQ_STAGE = os.path.join(DIR_DATA, "stage.csv")
ARQ_REJEITADOS = os.path.join(DIR_DATA, "rejeitados.csv")
ARQ_OUTPUT = os.path.join(DIR_DATA, "output.csv")

ARQ_LOG = os.path.join(DIR_LOGS, "execucao.log")

MIN_REGISTROS_EXTRACAO = 10_000

QTD_CLIENTES = 2_000
QTD_PEDIDOS = 12_000
# seed aleatória: cada execução de gerar_dados.py gera uma base diferente.
# para testes e reprodutibilidade, troque por um valor fixo (ex.: SEMENTE = 42)
SEMENTE = random.randint(0, 1_000_000)
