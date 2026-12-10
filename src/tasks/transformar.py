"""Tarefa de transformação: limpa, valida e enriquece data/input.csv."""

import re

from config import ARQ_INPUT, ARQ_REJEITADOS, ARQ_STAGE
from excecoes import ErroTransformacao
from task import Task
from utils.arquivos import LeitorCSV, escrever_csv
from validadores import (
    ValidadorData,
    ValidadorEmail,
    ValidadorNaoVazio,
    ValidadorPositivo,
    ValidadorUF,
)

COLUNAS_STAGE = [
    "id_pedido",
    "data_pedido",
    "ano_mes",
    "id_cliente",
    "nome_cliente",
    "email",
    "cpf_mascarado",
    "cidade",
    "uf",
    "produto",
    "categoria",
    "quantidade",
    "preco_unitario",
    "valor_total",
    "status",
]


# ---------- Funções de limpeza (testadas isoladamente em tests/) ----------


def normalizar_texto(texto: str) -> str:
    """Remove espaços nas pontas e espaços repetidos no meio."""
    return " ".join(texto.split())


def normalizar_data(texto: str) -> str:
    """Converte 'DD/MM/AAAA' em 'AAAA-MM-DD'. Outros formatos ficam como estão."""
    texto = texto.strip()
    encontrado = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", texto)
    if encontrado:
        dia, mes, ano = encontrado.groups()
        return f"{ano}-{mes}-{dia}"
    return texto


def normalizar_preco(texto: str) -> float:
    """Converte '1234.56', 'R$ 1.234,56' ou '1234,56' em float.

    Lança ValueError quando o texto não representa um número.
    """
    limpo = re.sub(r"[R$\s]", "", texto)
    if "," in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    return float(limpo)


def converter_inteiro(texto: str) -> int | None:
    try:
        return int(texto)
    except ValueError:
        return None


def mascarar_cpf(cpf: str) -> str:
    """'123.456.789-00' -> '***.***.***-00'"""
    return re.sub(r"\d{3}\.\d{3}\.\d{3}", "***.***.***", cpf)


# ------------------------------- Tarefa -----------------------------------


class Transformar(Task):
    """Limpa e valida os pedidos. Válidos vão para stage.csv e inválidos para
    rejeitados.csv, com o motivo da rejeição.
    """

    def __init__(
        self,
        arq_entrada: str = ARQ_INPUT,
        arq_saida: str = ARQ_STAGE,
        arq_rejeitados: str = ARQ_REJEITADOS,
    ):
        super().__init__("Transformar")
        self.arq_entrada = arq_entrada
        self.arq_saida = arq_saida
        self.arq_rejeitados = arq_rejeitados
        self.validador_texto = ValidadorNaoVazio()
        self.validador_email = ValidadorEmail()
        self.validador_uf = ValidadorUF()
        self.validador_data = ValidadorData()
        self.validador_positivo = ValidadorPositivo()

    def _tratar(self, registro: dict) -> tuple[dict, list[str]]:
        """Devolve o registro limpo e a lista de problemas encontrados."""
        quantidade = converter_inteiro(registro["quantidade"])
        try:
            preco = normalizar_preco(registro["preco_unitario"])
        except ValueError:
            preco = None

        limpo = {
            "id_pedido": registro["id_pedido"],
            "data_pedido": normalizar_data(registro["data_pedido"]),
            "id_cliente": registro["id_cliente"],
            "nome_cliente": normalizar_texto(registro["nome_cliente"]).title(),
            "email": registro["email"].strip().lower(),
            "cpf_mascarado": mascarar_cpf(registro["cpf"]),
            "cidade": normalizar_texto(registro["cidade"]),
            "uf": registro["uf"].strip().upper(),
            "produto": normalizar_texto(registro["produto"]),
            "categoria": normalizar_texto(registro["categoria"]),
            "quantidade": quantidade,
            "preco_unitario": preco,
            "status": registro["status"].strip().lower(),
        }

        verificacoes = [
            ("nome_cliente", limpo["nome_cliente"], self.validador_texto),
            ("email", limpo["email"], self.validador_email),
            ("uf", limpo["uf"], self.validador_uf),
            ("data_pedido", limpo["data_pedido"], self.validador_data),
            ("quantidade", quantidade, self.validador_positivo),
            ("preco_unitario", preco, self.validador_positivo),
        ]
        problemas = [
            f"{campo}: {validador.mensagem}"
            for campo, valor, validador in verificacoes
            if not validador.validar(valor)
        ]

        if not problemas:
            limpo["ano_mes"] = limpo["data_pedido"][:7]
            limpo["valor_total"] = round(quantidade * preco, 2)
        return limpo, problemas

    def executar(self) -> int:
        try:
            registros = LeitorCSV().ler(self.arq_entrada)
        except FileNotFoundError as erro:
            raise ErroTransformacao(
                f"Arquivo de entrada não encontrado: {self.arq_entrada}"
            ) from erro

        faltando = set(["id_pedido", "quantidade", "preco_unitario"]) - set(
            registros[0] if registros else []
        )
        if faltando:
            raise ErroTransformacao(f"Colunas ausentes na entrada: {sorted(faltando)}")

        validos, rejeitados = [], []
        pedidos_vistos = set()

        for registro in registros:
            if registro["id_pedido"] in pedidos_vistos:
                rejeitados.append({**registro, "motivo": "pedido duplicado"})
                continue
            pedidos_vistos.add(registro["id_pedido"])

            limpo, problemas = self._tratar(registro)
            if problemas:
                rejeitados.append({**registro, "motivo": "; ".join(problemas)})
            else:
                validos.append(limpo)

        if not validos:
            raise ErroTransformacao("Nenhum registro válido após a transformação.")

        escrever_csv(self.arq_saida, validos, COLUNAS_STAGE)
        colunas_rejeitados = list(registros[0]) + ["motivo"]
        escrever_csv(self.arq_rejeitados, rejeitados, colunas_rejeitados)
        return len(validos)
