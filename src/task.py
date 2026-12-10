"""Classe base das tarefas da pipeline."""

from abc import ABC, abstractmethod

from utils.logger import registrar_execucao


class Task(ABC):
    """Tarefa abstrata.

    As subclasses implementam apenas ``executar``. O método ``run`` é quem a
    pipeline chama: ele já vem decorado com o registro de tempo e log, então
    toda tarefa ganha esse comportamento sem repetir código.
    """

    def __init__(self, nome: str):
        self.nome = nome

    @registrar_execucao
    def run(self):
        return self.executar()

    @abstractmethod
    def executar(self):
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(nome='{self.nome}')"
