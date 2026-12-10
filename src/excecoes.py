"""Hierarquia de exceções de domínio da pipeline.

Um ``except ErroPipeline`` captura qualquer erro de etapa
(ErroExtracao, ErroTransformacao, ErroCarga).
"""


class ErroPipeline(Exception):
    "Classe geral de erros da pipeline"


class ErroExtracao(ErroPipeline):
    "Erro na etapa de extração"


class ErroTransformacao(ErroPipeline):
    "Erro na etapa de transformação"


class ErroCarga(ErroPipeline):
    "Erro na etapa de carga"
