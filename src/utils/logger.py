"""Configuração do log em arquivo e decorator de registro de execução."""

import logging
import os
from time import perf_counter

from config import ARQ_LOG


def configurar_logger(arquivo: str = ARQ_LOG) -> None:
    """Configura o logging para gravar em arquivo no formato exigido.

    Exemplo de linha: ``[2025-06-17 14:32:12] Extrair: OK - 0.002s``
    """
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    logging.basicConfig(
        filename=arquivo,
        level=logging.INFO,
        format="[%(asctime)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8",
        force=True,
    )


def registrar_execucao(metodo):
    """Decorator que mede o tempo da tarefa, imprime o status e grava o log.

    Deve decorar um método de uma classe que possua o atributo ``nome``.
    Em caso de erro, registra FALHA no log e relança a exceção para que a
    pipeline decida o que fazer.
    """

    def wrapper(tarefa, *args, **kwargs):
        print(f"Executando tarefa: {tarefa.nome}")
        inicio = perf_counter()
        try:
            resultado = metodo(tarefa, *args, **kwargs)
        except Exception as erro:
            duracao = perf_counter() - inicio
            logging.error(f"{tarefa.nome}: FALHA - {duracao:.3f}s - {erro}")
            print(f"Tarefa {tarefa.nome} falhou: {erro}\n")
            raise
        duracao = perf_counter() - inicio
        logging.info(f"{tarefa.nome}: OK - {duracao:.3f}s")
        print(f"Tarefa {tarefa.nome} finalizada com sucesso.\n")
        return resultado

    return wrapper
