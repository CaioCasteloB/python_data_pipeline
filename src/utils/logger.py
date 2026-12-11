import logging
import os
from time import perf_counter

from config import ARQ_LOG


def configurar_logger(arquivo: str = ARQ_LOG) -> None:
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
