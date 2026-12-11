from abc import ABC, abstractmethod


class Validador(ABC):
    mensagem = "valor inválido"

    @abstractmethod
    def validar(self, dado) -> bool:
        pass
