import logging

import pytest

from excecoes import ErroPipeline
from pipeline import Pipeline
from task import Task
from utils.logger import configurar_logger


class TarefaOk(Task):
    def executar(self):
        return "ok"


class TarefaFalha(Task):
    def executar(self):
        raise ErroPipeline("falha simulada")


@pytest.fixture
def arquivo_log(tmp_path):
    caminho = tmp_path / "logs" / "execucao.log"
    configurar_logger(str(caminho))
    yield caminho
    logging.shutdown()


def test_pipeline_executa_todas_as_tarefas(arquivo_log, capsys):
    pipeline = Pipeline()
    pipeline.adicionar(TarefaOk("A"))
    pipeline.adicionar(TarefaOk("B"))

    assert pipeline.executar() is True

    saida = capsys.readouterr().out
    assert "Executando tarefa: A" in saida
    assert "Tarefa B finalizada com sucesso." in saida

    linhas = arquivo_log.read_text(encoding="utf-8").splitlines()
    assert len(linhas) == 2
    assert linhas[0].startswith("[") and "A: OK - " in linhas[0]


def test_pipeline_interrompe_apos_falha(arquivo_log, capsys):
    pipeline = Pipeline()
    pipeline.adicionar(TarefaFalha("Quebra"))
    pipeline.adicionar(TarefaOk("Nunca"))

    assert pipeline.executar() is False

    saida = capsys.readouterr().out
    assert "Executando tarefa: Nunca" not in saida
    assert "Quebra: FALHA" in arquivo_log.read_text(encoding="utf-8")


def test_pipeline_aceita_somente_task():
    with pytest.raises(TypeError):
        Pipeline().adicionar("não sou uma tarefa")


def test_task_e_abstrata():
    with pytest.raises(TypeError):
        Task("abstrata")
