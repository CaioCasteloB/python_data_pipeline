"""Testes de integração das tarefas com arquivos pequenos em pasta temporária."""

import json

import pytest

from excecoes import ErroCarga, ErroExtracao
from tasks import Carregar, Extrair, Transformar
from utils.arquivos import LeitorCSV, escrever_csv

CLIENTES = [
    {"id_cliente": 1, "nome": "  ANA SOUZA ", "email": "ana@email.com",
     "cpf": "111.222.333-44", "cidade": "Fortaleza", "uf": "ce"},
    {"id_cliente": 2, "nome": "Bruno Lima", "email": "brunoemail.com",
     "cpf": "555.666.777-88", "cidade": "Recife", "uf": "PE"},
]  # fmt: skip

COLUNAS_PEDIDOS = [
    "id_pedido", "id_cliente", "data_pedido", "produto", "categoria",
    "quantidade", "preco_unitario", "status",
]  # fmt: skip

PEDIDOS = [
    # válido, com data e preço em formato brasileiro
    {"id_pedido": "1", "id_cliente": "1", "data_pedido": "14/03/2025",
     "produto": "Mouse", "categoria": "Informática", "quantidade": "2",
     "preco_unitario": "R$ 1.000,50", "status": " APROVADO "},
    # duplicado
    {"id_pedido": "1", "id_cliente": "1", "data_pedido": "14/03/2025",
     "produto": "Mouse", "categoria": "Informática", "quantidade": "2",
     "preco_unitario": "R$ 1.000,50", "status": " APROVADO "},
    # e-mail do cliente 2 é inválido
    {"id_pedido": "2", "id_cliente": "2", "data_pedido": "2025-03-15",
     "produto": "Livro", "categoria": "Livros", "quantidade": "1",
     "preco_unitario": "60.00", "status": "aprovado"},
    # quantidade inválida
    {"id_pedido": "3", "id_cliente": "1", "data_pedido": "2025-03-16",
     "produto": "Livro", "categoria": "Livros", "quantidade": "0",
     "preco_unitario": "60.00", "status": "aprovado"},
]  # fmt: skip


@pytest.fixture
def fontes(tmp_path):
    arq_clientes = tmp_path / "raw" / "clientes.json"
    arq_clientes.parent.mkdir()
    arq_clientes.write_text(json.dumps(CLIENTES), encoding="utf-8")

    arq_pedidos = tmp_path / "raw" / "pedidos.csv"
    escrever_csv(str(arq_pedidos), PEDIDOS, COLUNAS_PEDIDOS)
    return tmp_path, str(arq_clientes), str(arq_pedidos)


def test_extrair_consolida_fontes(fontes):
    pasta, arq_clientes, arq_pedidos = fontes
    saida = str(pasta / "input.csv")

    total = Extrair(arq_clientes, arq_pedidos, saida, minimo_registros=1).executar()

    assert total == len(PEDIDOS)
    primeiro = LeitorCSV().ler(saida)[0]
    assert primeiro["nome_cliente"] == "  ANA SOUZA "  # extração não limpa dados


def test_extrair_exige_minimo_de_registros(fontes):
    pasta, arq_clientes, arq_pedidos = fontes
    tarefa = Extrair(arq_clientes, arq_pedidos, str(pasta / "input.csv"))

    with pytest.raises(ErroExtracao, match="mínimo"):
        tarefa.executar()


def test_extrair_arquivo_inexistente(tmp_path):
    tarefa = Extrair(
        str(tmp_path / "nao_existe.json"),
        str(tmp_path / "x.csv"),
        str(tmp_path / "i.csv"),
    )
    with pytest.raises(ErroExtracao, match="não encontrado"):
        tarefa.executar()


def test_fluxo_completo(fontes):
    pasta, arq_clientes, arq_pedidos = fontes
    arq_input, arq_stage = str(pasta / "input.csv"), str(pasta / "stage.csv")
    arq_rejeitados, arq_output = (
        str(pasta / "rejeitados.csv"),
        str(pasta / "output.csv"),
    )

    Extrair(arq_clientes, arq_pedidos, arq_input, minimo_registros=1).executar()
    validos = Transformar(arq_input, arq_stage, arq_rejeitados).executar()
    Carregar(arq_stage, arq_output).executar()

    assert validos == 1
    stage = LeitorCSV().ler(arq_stage)[0]
    assert stage["nome_cliente"] == "Ana Souza"
    assert stage["uf"] == "CE"
    assert stage["data_pedido"] == "2025-03-14"
    assert stage["valor_total"] == "2001.0"
    assert stage["cpf_mascarado"] == "***.***.***-44"

    motivos = [r["motivo"] for r in LeitorCSV().ler(arq_rejeitados)]
    assert "pedido duplicado" in motivos
    assert any("email" in m for m in motivos)
    assert any("quantidade" in m for m in motivos)

    output = LeitorCSV().ler(arq_output)
    assert output == [
        {"ano_mes": "2025-03", "uf": "CE", "categoria": "Informática",
         "qtd_pedidos": "1", "qtd_itens": "2", "receita_total": "2001.0",
         "ticket_medio": "2001.0"}
    ]  # fmt: skip


def test_carregar_sem_stage(tmp_path):
    with pytest.raises(ErroCarga):
        Carregar(str(tmp_path / "nao_existe.csv"), str(tmp_path / "o.csv")).executar()
