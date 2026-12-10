"""Tarefa de extração: lê as fontes brutas e consolida em data/input.csv."""

from config import ARQ_CLIENTES, ARQ_INPUT, ARQ_PEDIDOS, MIN_REGISTROS_EXTRACAO
from excecoes import ErroExtracao
from task import Task
from utils.arquivos import FabricaLeitores, escrever_csv

COLUNAS_CLIENTES = {"id_cliente", "nome", "email", "cpf", "cidade", "uf"}
COLUNAS_PEDIDOS = {
    "id_pedido",
    "id_cliente",
    "data_pedido",
    "produto",
    "categoria",
    "quantidade",
    "preco_unitario",
    "status",
}
COLUNAS_INPUT = [
    "id_pedido",
    "id_cliente",
    "data_pedido",
    "produto",
    "categoria",
    "quantidade",
    "preco_unitario",
    "status",
    "nome_cliente",
    "email",
    "cpf",
    "cidade",
    "uf",
]


class Extrair(Task):
    """Lê clientes (JSON) e pedidos (CSV), confere o schema e o volume mínimo,
    e grava os pedidos enriquecidos com os dados do cliente, ainda sem limpeza.
    """

    def __init__(
        self,
        arq_clientes: str = ARQ_CLIENTES,
        arq_pedidos: str = ARQ_PEDIDOS,
        arq_saida: str = ARQ_INPUT,
        minimo_registros: int = MIN_REGISTROS_EXTRACAO,
    ):
        super().__init__("Extrair")
        self.arq_clientes = arq_clientes
        self.arq_pedidos = arq_pedidos
        self.arq_saida = arq_saida
        self.minimo_registros = minimo_registros

    def _ler_fonte(self, caminho: str, colunas_obrigatorias: set) -> list[dict]:
        try:
            registros = FabricaLeitores.criar(caminho).ler(caminho)
        except FileNotFoundError as erro:
            raise ErroExtracao(
                f"Arquivo não encontrado: {caminho}. Execute src/gerar_dados.py."
            ) from erro
        except ValueError as erro:
            raise ErroExtracao(f"Falha ao ler {caminho}: {erro}") from erro

        if not registros:
            raise ErroExtracao(f"O arquivo {caminho} está vazio.")

        faltando = colunas_obrigatorias - set(registros[0])
        if faltando:
            raise ErroExtracao(f"Colunas ausentes em {caminho}: {sorted(faltando)}")
        return registros

    def executar(self) -> int:
        clientes = self._ler_fonte(self.arq_clientes, COLUNAS_CLIENTES)
        pedidos = self._ler_fonte(self.arq_pedidos, COLUNAS_PEDIDOS)

        total = len(clientes) + len(pedidos)
        if total < self.minimo_registros:
            raise ErroExtracao(
                f"Foram extraídos {total} registros; o mínimo é {self.minimo_registros}."
            )

        # Índice de clientes por id (mantém a primeira ocorrência)
        indice_clientes = {}
        for cliente in clientes:
            indice_clientes.setdefault(str(cliente["id_cliente"]), cliente)

        consolidados = []
        for pedido in pedidos:
            cliente = indice_clientes.get(str(pedido["id_cliente"]), {})
            consolidados.append(
                {
                    **{coluna: pedido[coluna] for coluna in COLUNAS_PEDIDOS},
                    "nome_cliente": cliente.get("nome", ""),
                    "email": cliente.get("email", ""),
                    "cpf": cliente.get("cpf", ""),
                    "cidade": cliente.get("cidade", ""),
                    "uf": cliente.get("uf", ""),
                }
            )

        escrever_csv(self.arq_saida, consolidados, COLUNAS_INPUT)
        return len(consolidados)
