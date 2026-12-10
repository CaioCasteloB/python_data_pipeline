"""Gera os dados sintéticos de entrada com a biblioteca Faker.

Cria duas fontes em formatos diferentes:
- data/raw/clientes.json  (cadastro de clientes)
- data/raw/pedidos.csv    (pedidos de um e-commerce)

Alguns registros recebem "sujeira" de propósito (e-mails inválidos, datas e
preços em formatos diferentes, quantidades vazias, duplicatas...), para que a
etapa de transformação tenha o que tratar.

Uso: python src/gerar_dados.py
"""

import json
import os
from datetime import date

from faker import Faker

from config import (
    ARQ_CLIENTES,
    ARQ_PEDIDOS,
    QTD_CLIENTES,
    QTD_PEDIDOS,
    SEMENTE,
)
from utils.arquivos import escrever_csv

# produto: (categoria, preço base)
PRODUTOS = {
    "Notebook": ("Informática", 3500.00),
    "Monitor": ("Informática", 1100.00),
    "Teclado": ("Informática", 150.00),
    "Mouse": ("Informática", 80.00),
    "Smartphone": ("Telefonia", 2200.00),
    "Fone de ouvido": ("Telefonia", 250.00),
    "Carregador": ("Telefonia", 90.00),
    "Geladeira": ("Eletrodomésticos", 3800.00),
    "Micro-ondas": ("Eletrodomésticos", 700.00),
    "Liquidificador": ("Eletrodomésticos", 180.00),
    "Sofá": ("Móveis", 2500.00),
    "Mesa": ("Móveis", 900.00),
    "Cadeira": ("Móveis", 450.00),
    "Box de livros": ("Livros", 200.00),
    "Livro": ("Livros", 60.00),
}

# Lista com repetições = pesos: 70% aprovado, 20% pendente, 10% cancelado
STATUS = ["aprovado"] * 7 + ["pendente"] * 2 + ["cancelado"]

COLUNAS_PEDIDOS = [
    "id_pedido",
    "id_cliente",
    "data_pedido",
    "produto",
    "categoria",
    "quantidade",
    "preco_unitario",
    "status",
]


def chance(fake: Faker, percentual: int) -> bool:
    """Retorna True em aproximadamente ``percentual``% das chamadas."""
    return fake.random_int(1, 100) <= percentual


def formatar_preco_br(valor: float) -> str:
    """3500.5 -> 'R$ 3.500,50'"""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def gerar_clientes(fake: Faker, quantidade: int) -> list[dict]:
    clientes = []
    for id_cliente in range(1, quantidade + 1):
        nome = fake.name()
        email = fake.email()
        uf = fake.estado_sigla()

        if chance(fake, 3):
            email = email.replace("@", "")  # e-mail inválido
        if chance(fake, 5):
            nome = f"  {nome.upper()} "  # espaços e caixa alta
        if chance(fake, 3):
            uf = uf.lower()

        clientes.append(
            {
                "id_cliente": id_cliente,
                "nome": nome,
                "email": email,
                "cpf": fake.cpf(),
                "cidade": fake.city(),
                "uf": uf,
                "data_cadastro": fake.date_between_dates(
                    date(2022, 1, 1), date(2024, 12, 31)
                ).isoformat(),
            }
        )

    # ~1% de clientes duplicados
    duplicados = fake.random_elements(clientes, length=quantidade // 100, unique=True)
    return clientes + [dict(cliente) for cliente in duplicados]


def gerar_pedidos(fake: Faker, quantidade: int, qtd_clientes: int) -> list[dict]:
    pedidos = []
    for id_pedido in range(1, quantidade + 1):
        produto = fake.random_element(list(PRODUTOS))
        categoria, preco_base = PRODUTOS[produto]
        preco = round(preco_base * fake.pyfloat(min_value=0.85, max_value=1.15), 2)
        data = fake.date_between_dates(date(2025, 1, 1), date(2025, 12, 31))

        data_texto = data.isoformat()
        preco_texto = f"{preco:.2f}"
        quantidade_texto = str(fake.random_int(1, 5))
        id_cliente = fake.random_int(1, qtd_clientes)
        status = fake.random_element(STATUS)

        if chance(fake, 10):
            data_texto = data.strftime("%d/%m/%Y")  # formato brasileiro
        if chance(fake, 10):
            preco_texto = formatar_preco_br(preco)  # 'R$ 1.234,56'
        if chance(fake, 2):
            quantidade_texto = fake.random_element(["", "0", "-1"])
        if chance(fake, 1):
            id_cliente = qtd_clientes + fake.random_int(1, 500)  # cliente inexistente
        if chance(fake, 5):
            status = f" {status.upper()} "

        pedidos.append(
            {
                "id_pedido": id_pedido,
                "id_cliente": id_cliente,
                "data_pedido": data_texto,
                "produto": produto,
                "categoria": categoria,
                "quantidade": quantidade_texto,
                "preco_unitario": preco_texto,
                "status": status,
            }
        )

    # ~1% de pedidos duplicados
    duplicados = fake.random_elements(pedidos, length=quantidade // 100, unique=True)
    return pedidos + [dict(pedido) for pedido in duplicados]


def main() -> None:
    Faker.seed(SEMENTE)
    fake = Faker("pt_BR")

    clientes = gerar_clientes(fake, QTD_CLIENTES)
    pedidos = gerar_pedidos(fake, QTD_PEDIDOS, QTD_CLIENTES)

    os.makedirs(os.path.dirname(ARQ_CLIENTES), exist_ok=True)
    with open(ARQ_CLIENTES, "w", encoding="utf-8") as arquivo:
        json.dump(clientes, arquivo, ensure_ascii=False, indent=2)

    escrever_csv(ARQ_PEDIDOS, pedidos, COLUNAS_PEDIDOS)

    print(f"{len(clientes)} clientes gravados em {ARQ_CLIENTES}")
    print(f"{len(pedidos)} pedidos gravados em {ARQ_PEDIDOS}")
    print(f"Total de registros: {len(clientes) + len(pedidos)}")


if __name__ == "__main__":
    main()
