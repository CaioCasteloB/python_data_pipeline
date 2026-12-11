from abc import ABC, abstractmethod

from utils.logger import registrar_execucao


class Task(ABC):
    def __init__(self, nome: str):
        self.nome = nome

    # a pipeline chama run(), que já registra tempo e log
    @registrar_execucao
    def run(self):
        return self.executar()

    @abstractmethod
    def executar(self):
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(nome='{self.nome}')"
