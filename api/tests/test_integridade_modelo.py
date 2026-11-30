"""O modelo só é carregado se o hash do arquivo conferir."""
import shutil

import pytest

from modelo import ARQUIVO_HASH, ARQUIVO_MODELO, ModeloAdulteradoError, carregar_modelo


def test_modelo_integro_carrega():
    assert carregar_modelo() is not None


def test_modelo_adulterado_e_recusado(tmp_path):
    copia = tmp_path / "pipeline.pkl"
    shutil.copy(ARQUIVO_MODELO, copia)
    with open(copia, "ab") as arquivo:
        arquivo.write(b"\x00")
    with pytest.raises(ModeloAdulteradoError):
        carregar_modelo(copia, ARQUIVO_HASH)
