import pytest

from validadores import (
    ValidadorData,
    ValidadorEmail,
    ValidadorNaoVazio,
    ValidadorPositivo,
    ValidadorUF,
)


@pytest.mark.parametrize(
    "email, esperado",
    [
        ("maria@email.com", True),
        ("joao.silva@empresa.com.br", True),
        ("mariaemail.com", False),
        ("maria @email.com", False),
        ("", False),
        (None, False),
    ],
)
def test_validador_email(email, esperado):
    assert ValidadorEmail().validar(email) is esperado


@pytest.mark.parametrize(
    "valor, esperado",
    [(1, True), (2.5, True), (0, False), (-1, False), (None, False), (True, False)],
)
def test_validador_positivo(valor, esperado):
    assert ValidadorPositivo().validar(valor) is esperado


@pytest.mark.parametrize(
    "uf, esperado", [("CE", True), ("SP", True), ("ce", False), ("XX", False)]
)
def test_validador_uf(uf, esperado):
    assert ValidadorUF().validar(uf) is esperado


@pytest.mark.parametrize(
    "data, esperado",
    [("2025-03-14", True), ("14/03/2025", False), ("", False)],
)
def test_validador_data(data, esperado):
    assert ValidadorData().validar(data) is esperado


@pytest.mark.parametrize("texto, esperado", [("Ana", True), ("", False), ("  ", False)])
def test_validador_nao_vazio(texto, esperado):
    assert ValidadorNaoVazio().validar(texto) is esperado
