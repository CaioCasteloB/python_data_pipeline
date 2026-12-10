"""Executável principal da pipeline.

Uso: python src/main.py
"""

import sys

from pipeline import Pipeline
from tasks import Carregar, Extrair, Transformar
from utils.logger import configurar_logger


def main() -> int:
    configurar_logger()

    pipeline = Pipeline()
    pipeline.adicionar(Extrair())
    pipeline.adicionar(Transformar())
    pipeline.adicionar(Carregar())

    sucesso = pipeline.executar()
    return 0 if sucesso else 1


if __name__ == "__main__":
    sys.exit(main())
