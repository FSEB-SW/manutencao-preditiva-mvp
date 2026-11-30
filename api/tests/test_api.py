"""Testes da API de predição.

Os casos seguem a técnica funcional: uma entrada válida por classe de
equivalência, uma inválida por vez (sem combinar inválidas) e os valores
limite de cada faixa (no limite é aceito, logo fora dele é recusado).
"""
import pytest

from app import app

VALIDO = {
    "tipo": "M",
    "temp_ar_k": 298.1,
    "temp_processo_k": 308.6,
    "rotacao_rpm": 1551,
    "torque_nm": 42.8,
    "desgaste_min": 20,
}

FAIXAS = {
    "temp_ar_k": (290, 310),
    "temp_processo_k": (300, 320),
    "rotacao_rpm": (1000, 3000),
    "torque_nm": (0, 100),
    "desgaste_min": (0, 300),
}


@pytest.fixture()
def cliente():
    app.config["TESTING"] = True
    return app.test_client()


def prever(cliente, **alteracoes):
    return cliente.post("/predicao", json={**VALIDO, **alteracoes})


def test_info_do_modelo(cliente):
    resposta = cliente.get("/modelo")
    assert resposta.status_code == 200
    assert {"algoritmo", "hiperparametros", "metricas_teste"} <= resposta.get_json().keys()


@pytest.mark.parametrize("tipo", ["L", "M", "H"])
def test_predicao_valida_para_cada_tipo(cliente, tipo):
    resposta = prever(cliente, tipo=tipo)
    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert corpo["classe"] in (0, 1)
    assert corpo["rotulo"] in ("Sem falha prevista", "Falha prevista")


def test_operacao_normal_nao_preve_falha(cliente):
    assert prever(cliente).get_json()["classe"] == 0


def test_sobrecarga_com_ferramenta_gasta_preve_falha(cliente):
    resposta = prever(cliente, tipo="L", rotacao_rpm=1310, torque_nm=62.4, desgaste_min=215)
    assert resposta.get_json()["classe"] == 1


@pytest.mark.parametrize("campo", list(VALIDO))
def test_campo_ausente_e_recusado(cliente, campo):
    entrada = {k: v for k, v in VALIDO.items() if k != campo}
    assert cliente.post("/predicao", json=entrada).status_code == 422


def test_campo_a_mais_e_recusado(cliente):
    assert prever(cliente, operador="123").status_code == 422


@pytest.mark.parametrize("tipo", ["X", "l", "", "LM"])
def test_tipo_invalido_e_recusado(cliente, tipo):
    assert prever(cliente, tipo=tipo).status_code == 422


def test_valor_nao_numerico_e_recusado(cliente):
    assert prever(cliente, torque_nm="alto").status_code == 422


@pytest.mark.parametrize("campo,valor", [(c, v) for c, faixa in FAIXAS.items() for v in faixa])
def test_valor_no_limite_e_aceito(cliente, campo, valor):
    assert prever(cliente, **{campo: valor}).status_code == 200


@pytest.mark.parametrize("campo,valor", [(c, v) for c, (minimo, maximo) in FAIXAS.items()
                                         for v in (minimo - 0.01, maximo + 0.01)])
def test_valor_fora_do_limite_e_recusado(cliente, campo, valor):
    assert prever(cliente, **{campo: valor}).status_code == 422
