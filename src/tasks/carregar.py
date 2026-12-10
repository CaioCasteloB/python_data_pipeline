"""Tarefa de carga: agrega data/stage.csv na camada analítica data/output.csv."""

from config import ARQ_OUTPUT, ARQ_STAGE
from excecoes import ErroCarga
from task import Task
from utils.arquivos import LeitorCSV, escrever_csv

COLUNAS_OUTPUT = [
    "ano_mes",
    "uf",
    "categoria",
    "qtd_pedidos",
    "qtd_itens",
    "receita_total",
    "ticket_medio",
]


class Carregar(Task):
    """Considera apenas pedidos aprovados e calcula, por mês, UF e categoria:
    quantidade de pedidos, itens vendidos, receita total e ticket médio.
    """

    def __init__(self, arq_entrada: str = ARQ_STAGE, arq_saida: str = ARQ_OUTPUT):
        super().__init__("Carregar")
        self.arq_entrada = arq_entrada
        self.arq_saida = arq_saida

    def executar(self) -> int:
        try:
            registros = LeitorCSV().ler(self.arq_entrada)
        except FileNotFoundError as erro:
            raise ErroCarga(
                f"Arquivo de stage não encontrado: {self.arq_entrada}"
            ) from erro

        aprovados = [r for r in registros if r["status"] == "aprovado"]
        if not aprovados:
            raise ErroCarga("Não há pedidos aprovados para carregar.")

        agregados = {}
        try:
            for pedido in aprovados:
                chave = (pedido["ano_mes"], pedido["uf"], pedido["categoria"])
                grupo = agregados.setdefault(
                    chave, {"qtd_pedidos": 0, "qtd_itens": 0, "receita_total": 0.0}
                )
                grupo["qtd_pedidos"] += 1
                grupo["qtd_itens"] += int(pedido["quantidade"])
                grupo["receita_total"] += float(pedido["valor_total"])
        except (KeyError, ValueError) as erro:
            raise ErroCarga(f"Registro inconsistente no stage: {erro}") from erro

        saida = [
            {
                "ano_mes": ano_mes,
                "uf": uf,
                "categoria": categoria,
                "qtd_pedidos": grupo["qtd_pedidos"],
                "qtd_itens": grupo["qtd_itens"],
                "receita_total": round(grupo["receita_total"], 2),
                "ticket_medio": round(grupo["receita_total"] / grupo["qtd_pedidos"], 2),
            }
            for (ano_mes, uf, categoria), grupo in sorted(agregados.items())
        ]

        escrever_csv(self.arq_saida, saida, COLUNAS_OUTPUT)
        return len(saida)
