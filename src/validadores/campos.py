"""Validadores concretos usados na etapa de transformação."""

import re

from .base import Validador

UFS_BRASIL = {
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG",
    "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE",
    "TO",
}  # fmt: skip


class ValidadorEmail(Validador):
    mensagem = "e-mail inválido"
    padrao = r"^\S+@\S+\.\S+$"

    def validar(self, dado) -> bool:
        return isinstance(dado, str) and re.match(self.padrao, dado) is not None


class ValidadorData(Validador):
    """Aceita datas no formato ISO (AAAA-MM-DD)."""

    mensagem = "data inválida"
    padrao = r"^\d{4}-\d{2}-\d{2}$"

    def validar(self, dado) -> bool:
        return isinstance(dado, str) and re.match(self.padrao, dado) is not None


class ValidadorPositivo(Validador):
    """Números maiores que zero. Booleanos não são aceitos como números."""

    mensagem = "valor não positivo"

    def validar(self, dado) -> bool:
        if isinstance(dado, bool) or not isinstance(dado, (int, float)):
            return False
        return dado > 0


class ValidadorUF(Validador):
    mensagem = "UF inválida"

    def validar(self, dado) -> bool:
        return dado in UFS_BRASIL


class ValidadorNaoVazio(Validador):
    mensagem = "campo vazio"

    def validar(self, dado) -> bool:
        return isinstance(dado, str) and dado.strip() != ""
