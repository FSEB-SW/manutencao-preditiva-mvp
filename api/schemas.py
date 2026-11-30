"""Contratos da API.

As faixas aceitas cobrem com folga os valores observados no dataset AI4I 2020.
Fora delas o modelo estaria extrapolando, então a entrada é recusada (422)
em vez de devolver uma predição sem fundamento.
"""
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class CondicaoOperacaoSchema(BaseModel):
    """Condições de operação da máquina no momento da leitura."""
    model_config = ConfigDict(extra="forbid")

    tipo: Literal["L", "M", "H"] = Field(
        ..., examples=["L"], description="Variante de qualidade do produto: L (baixa), M (média) ou H (alta)")
    temp_ar_k: float = Field(..., examples=[298.1], ge=290, le=310, description="Temperatura do ar, em kelvin")
    temp_processo_k: float = Field(
        ..., examples=[308.6], ge=300, le=320, description="Temperatura do processo, em kelvin")
    rotacao_rpm: float = Field(..., examples=[1551], ge=1000, le=3000, description="Rotação do eixo, em rpm")
    torque_nm: float = Field(..., examples=[42.8], ge=0, le=100, description="Torque, em N.m")
    desgaste_min: float = Field(
        ..., examples=[0], ge=0, le=300, description="Desgaste acumulado da ferramenta, em minutos de uso")


class PredicaoViewSchema(BaseModel):
    """Resultado da predição."""
    classe: int = 0
    rotulo: str = "Sem falha prevista"
    probabilidade_falha: Optional[float] = None


class ModeloViewSchema(BaseModel):
    """Informações do modelo embarcado."""
    algoritmo: str
    hiperparametros: dict
    metricas_teste: dict
    versao_scikit_learn: str
    treinado_em: str


class ErroSchema(BaseModel):
    """Mensagem de erro."""
    mensagem: str
