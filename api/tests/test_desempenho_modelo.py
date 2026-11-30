"""Portão de desempenho do modelo.

Carrega o modelo embarcado (com a conferência de hash) e o golden dataset, que é
o conjunto de teste reservado no notebook e nunca visto no treino. Se um modelo
novo for colocado em api/modelo/ e não atingir os limites abaixo, o teste falha
e a implantação é barrada no CI.

Os limites foram definidos pelo desempenho do modelo atual no teste, com folga,
e acima da linha de base trivial ("nunca falha"), que tem recall e F1 iguais a zero.
"""
from pathlib import Path

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

from modelo import Preditor, carregar_modelo

GOLDEN = Path(__file__).parent / "dados" / "golden.csv"

# Requisitos de desempenho do modelo (classe falha).
LIMIAR_F1 = 0.75
LIMIAR_RECALL = 0.75
LIMIAR_PRECISAO = 0.70
# A acurácia só vale se superar quem responde sempre "sem falha" (cerca de 96,6%).
LIMIAR_ACURACIA = 0.98


@pytest.fixture(scope="module")
def resultado():
    golden = pd.read_csv(GOLDEN)
    preditor = Preditor(carregar_modelo())
    previsto = preditor.prever_lote(golden)
    return golden["falha"], previsto


def test_golden_dataset_tem_as_duas_classes():
    golden = pd.read_csv(GOLDEN)
    assert set(golden["falha"].unique()) == {0, 1}
    assert len(golden) >= 1000


def test_f1_da_classe_falha(resultado):
    real, previsto = resultado
    assert f1_score(real, previsto) >= LIMIAR_F1


def test_recall_da_classe_falha(resultado):
    """Das falhas reais, quantas o modelo detecta: falha não detectada é o erro mais caro."""
    real, previsto = resultado
    assert recall_score(real, previsto) >= LIMIAR_RECALL


def test_precisao_da_classe_falha(resultado):
    """Dos alarmes, quantos são falha de verdade: alarme falso demais faz a equipe ignorar o modelo."""
    real, previsto = resultado
    assert precision_score(real, previsto) >= LIMIAR_PRECISAO


def test_acuracia_supera_linha_de_base(resultado):
    real, previsto = resultado
    linha_de_base = (real == 0).mean()
    acuracia = accuracy_score(real, previsto)
    assert acuracia >= LIMIAR_ACURACIA
    assert acuracia > linha_de_base
