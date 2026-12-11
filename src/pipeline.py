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
        for tarefa in self.tarefas:
            try:
                tarefa.run()
            except ErroPipeline:
                print(f"Pipeline interrompida na tarefa {tarefa.nome}.")
                return False
        return True
