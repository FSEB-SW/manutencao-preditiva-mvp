"""Carga do modelo embarcado e predição.

O arquivo do modelo é um pickle. Desserializar um pickle executa código, então
o arquivo só é carregado depois de conferir o hash SHA-256 contra o valor
registrado em `pipeline.sha256` (integridade do artefato).
"""
import hashlib
import json
import pickle
from pathlib import Path

import pandas as pd

from atributos import derivar_atributos

PASTA_MODELO = Path(__file__).parent / "modelo"
ARQUIVO_MODELO = PASTA_MODELO / "pipeline.pkl"
ARQUIVO_HASH = PASTA_MODELO / "pipeline.sha256"
ARQUIVO_METADADOS = PASTA_MODELO / "metadados.json"

ROTULOS = {0: "Sem falha prevista", 1: "Falha prevista"}


class ModeloAdulteradoError(Exception):
    """O hash do arquivo do modelo não confere com o registrado."""


def calcular_sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def carregar_modelo(caminho: Path = ARQUIVO_MODELO, caminho_hash: Path = ARQUIVO_HASH):
    esperado = caminho_hash.read_text(encoding="utf-8").split()[0]
    obtido = calcular_sha256(caminho)
    if obtido != esperado:
        raise ModeloAdulteradoError(
            f"Hash do modelo não confere: esperado {esperado}, obtido {obtido}")
    with open(caminho, "rb") as arquivo:
        return pickle.load(arquivo)


def carregar_metadados(caminho: Path = ARQUIVO_METADADOS) -> dict:
    return json.loads(caminho.read_text(encoding="utf-8"))


class Preditor:
    """Envolve o pipeline treinado e aplica a mesma preparação do notebook."""

    def __init__(self, pipeline):
        self.pipeline = pipeline

    def prever_lote(self, dados: pd.DataFrame):
        return self.pipeline.predict(derivar_atributos(dados))

    def prever(self, entrada: dict) -> dict:
        x = derivar_atributos(pd.DataFrame([entrada]))
        classe = int(self.pipeline.predict(x)[0])
        resultado = {"classe": classe, "rotulo": ROTULOS[classe], "probabilidade_falha": None}
        if hasattr(self.pipeline, "predict_proba"):
            resultado["probabilidade_falha"] = round(float(self.pipeline.predict_proba(x)[0][1]), 4)
        return resultado
