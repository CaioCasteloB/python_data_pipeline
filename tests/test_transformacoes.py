import pytest

from tasks.transformar import (
    converter_inteiro,
    mascarar_cpf,
    normalizar_data,
    normalizar_preco,
    normalizar_texto,
)


@pytest.mark.parametrize(
    "entrada, esperado",
    [("1234.56", 1234.56), ("R$ 1.234,56", 1234.56), ("99,90", 99.9), ("80", 80.0)],
)
def test_normalizar_preco(entrada, esperado):
    assert normalizar_preco(entrada) == esperado


@pytest.mark.parametrize("entrada", ["", "abc", "R$"])
def test_normalizar_preco_invalido(entrada):
    with pytest.raises(ValueError):
        normalizar_preco(entrada)


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("14/03/2025", "2025-03-14"),
        ("2025-03-14", "2025-03-14"),
        (" 01/12/2025 ", "2025-12-01"),
    ],
)
def test_normalizar_data(entrada, esperado):
    assert normalizar_data(entrada) == esperado


def test_normalizar_texto():
    assert normalizar_texto("  MARIA   DA  SILVA ") == "MARIA DA SILVA"


@pytest.mark.parametrize(
    "entrada, esperado", [("3", 3), ("-1", -1), ("", None), ("a", None)]
)
def test_converter_inteiro(entrada, esperado):
    assert converter_inteiro(entrada) == esperado


def test_mascarar_cpf():
    assert mascarar_cpf("123.456.789-00") == "***.***.***-00"
