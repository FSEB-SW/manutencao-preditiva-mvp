from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

from logger import logger
from modelo import Preditor, carregar_metadados, carregar_modelo
from schemas import (CondicaoOperacaoSchema, ErroSchema, ModeloViewSchema,
                     PredicaoViewSchema)

info = Info(title="Manutenção Preditiva API", version="1.0.0",
            description="Classificação de falha de máquina com modelo de machine learning embarcado")
app = OpenAPI(__name__, info=info)
CORS(app)

preditor = Preditor(carregar_modelo())
metadados = carregar_metadados()
logger.info(f"Modelo carregado: {metadados['algoritmo']}")

home_tag = Tag(name="Documentação", description="Seleção de documentação: Swagger, Redoc ou RapiDoc")
modelo_tag = Tag(name="Modelo", description="Informações e predição do modelo de manutenção preditiva")


@app.get("/", tags=[home_tag])
def home():
    """Redireciona para /openapi, tela de escolha da documentação."""
    return redirect("/openapi")


@app.get("/modelo", tags=[modelo_tag], responses={"200": ModeloViewSchema})
def get_modelo():
    """Retorna o algoritmo, os hiperparâmetros e as métricas no conjunto de teste."""
    return metadados, 200


@app.post("/predicao", tags=[modelo_tag],
          responses={"200": PredicaoViewSchema, "400": ErroSchema})
def post_predicao(body: CondicaoOperacaoSchema):
    """Prevê se a máquina vai falhar nas condições de operação informadas."""
    try:
        resultado = preditor.prever(body.model_dump())
        logger.debug(f"Predição: {resultado}")
        return resultado, 200
    except Exception as erro:
        logger.warning(f"Erro na predição: {erro}")
        return {"mensagem": "Não foi possível fazer a predição."}, 400


if __name__ == "__main__":
    app.run(debug=False)
