"""Preparação dos atributos de entrada do modelo.

A mesma transformação é feita no notebook (seção 4). Ela fica fora do pipeline
do scikit-learn porque uma função própria, gravada dentro do pickle, só poderia
ser carregada se o módulo onde foi definida existisse também na aplicação.
O teste de desempenho (tests/test_desempenho_modelo.py) usa esta função com o
golden dataset, então qualquer divergência com o notebook derruba o teste.
"""
import math

import pandas as pd

# Atributos brutos que o usuário informa, na ordem do formulário.
ATRIBUTOS_BRUTOS = [
    "tipo",
    "temp_ar_k",
    "temp_processo_k",
    "rotacao_rpm",
    "torque_nm",
    "desgaste_min",
]

# Atributos que o modelo recebe, na ordem usada no treino.
ATRIBUTOS_MODELO = [
    "tipo",
    "temp_ar_k",
    "temp_processo_k",
    "rotacao_rpm",
    "torque_nm",
    "desgaste_min",
    "potencia_w",
    "delta_temp_k",
    "esforco_ferramenta",
]

# Variante de qualidade do produto: L (baixa), M (média), H (alta).
CODIGO_TIPO = {"L": 0, "M": 1, "H": 2}


def derivar_atributos(dados: pd.DataFrame) -> pd.DataFrame:
    """Codifica o tipo e acrescenta os atributos com significado físico."""
    x = dados[ATRIBUTOS_BRUTOS].copy()
    x["tipo"] = x["tipo"].map(CODIGO_TIPO)
    x["potencia_w"] = x["torque_nm"] * x["rotacao_rpm"] * 2 * math.pi / 60
    x["delta_temp_k"] = x["temp_processo_k"] - x["temp_ar_k"]
    x["esforco_ferramenta"] = x["desgaste_min"] * x["torque_nm"]
    return x[ATRIBUTOS_MODELO]
