"""Classe Pipeline: orquestra a execução das tarefas (composição)."""

from excecoes import ErroPipeline
from task import Task


class Pipeline:
    def __init__(self):
        self.tarefas: list[Task] = []

    def adicionar(self, tarefa: Task) -> None:
        if not isinstance(tarefa, Task):
            raise TypeError(f"{tarefa!r} não é uma Task.")
        self.tarefas.append(tarefa)

    def executar(self) -> bool:
        """Executa as tarefas em ordem.

        Se uma tarefa falhar com um erro de domínio, as seguintes não são
        executadas, pois dependem do arquivo gerado pela anterior.
        """
        for tarefa in self.tarefas:
            try:
                tarefa.run()
            except ErroPipeline:
                print(f"Pipeline interrompida na tarefa {tarefa.nome}.")
                return False
        return True
