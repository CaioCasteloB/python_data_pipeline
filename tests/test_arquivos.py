import pytest

from utils.arquivos import FabricaLeitores, LeitorCSV, LeitorJSON, escrever_csv


@pytest.mark.parametrize(
    "caminho, classe",
    [("dados.csv", LeitorCSV), ("dados.json", LeitorJSON), ("DADOS.CSV", LeitorCSV)],
)
def test_fabrica_cria_leitor_pelo_formato(caminho, classe):
    assert isinstance(FabricaLeitores.criar(caminho), classe)


def test_fabrica_rejeita_formato_desconhecido():
    with pytest.raises(ValueError, match="não suportado"):
        FabricaLeitores.criar("dados.xml")


def test_escrever_e_ler_csv(tmp_path):
    caminho = str(tmp_path / "saida" / "teste.csv")
    registros = [{"id": "1", "nome": "Ana"}, {"id": "2", "nome": "João"}]

    escrever_csv(caminho, registros, ["id", "nome"])

    assert LeitorCSV().ler(caminho) == registros


def test_leitor_json_exige_lista(tmp_path):
    caminho = tmp_path / "objeto.json"
    caminho.write_text('{"id": 1}', encoding="utf-8")

    with pytest.raises(ValueError):
        LeitorJSON().ler(str(caminho))
