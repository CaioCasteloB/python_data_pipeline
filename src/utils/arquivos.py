"""Leitura e escrita de arquivos.

Padrão Strategy: cada formato tem seu leitor, todos com o método ``ler``.
Padrão Factory: ``FabricaLeitores.criar`` escolhe o leitor pela extensão.
"""

import csv
import json
import os
from abc import ABC, abstractmethod


class Leitor(ABC):
    """Estratégia abstrata de leitura: devolve uma lista de dicionários."""

    @abstractmethod
    def ler(self, caminho: str) -> list[dict]:
        pass


class LeitorCSV(Leitor):
    def ler(self, caminho: str) -> list[dict]:
        with open(caminho, encoding="utf-8", newline="") as arquivo:
            return list(csv.DictReader(arquivo))


class LeitorJSON(Leitor):
    def ler(self, caminho: str) -> list[dict]:
        with open(caminho, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        if not isinstance(dados, list):
            raise ValueError(f"O JSON {caminho} deve conter uma lista de registros.")
        return dados


class FabricaLeitores:
    """Centraliza a criação dos leitores a partir da extensão do arquivo."""

    _leitores = {".csv": LeitorCSV, ".json": LeitorJSON}

    @staticmethod
    def criar(caminho: str) -> Leitor:
        extensao = os.path.splitext(caminho)[1].lower()
        if extensao not in FabricaLeitores._leitores:
            raise ValueError(f"Formato de arquivo não suportado: '{extensao}'")
        return FabricaLeitores._leitores[extensao]()


def escrever_csv(caminho: str, registros: list[dict], colunas: list[str]) -> None:
    """Grava uma lista de dicionários em CSV, criando a pasta se necessário."""
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(registros)
