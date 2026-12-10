# ABC = Abstract Base Classes
from abc import ABC, abstractmethod


class Validador(ABC):
    """Contrato dos validadores: recebem um dado e retornam True ou False."""

    mensagem = "valor inválido"

    @abstractmethod
    def validar(self, dado) -> bool:
        pass
