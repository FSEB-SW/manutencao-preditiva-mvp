# Manutenção preditiva: classificação de falhas de máquina

MVP da Sprint **Qualidade de Software, Segurança e Sistemas Inteligentes** da pós-graduação em Engenharia de Software da PUC-Rio. Autor: Julio Frois.

Um modelo de machine learning treinado com o dataset AI4I 2020 prevê, a partir das condições de operação de uma fresadora, se a máquina vai falhar. O modelo é servido de forma embarcada numa aplicação full stack: o back-end em Flask carrega o arquivo do modelo e o front-end recebe os dados e mostra a predição.

**Vídeo de apresentação:** https://youtu.be/5ZolF6sPfXk

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FSEB-SW/manutencao-preditiva-mvp/blob/main/notebook/manutencao_preditiva.ipynb)

| # | Entregável | Onde |
|---|---|---|
| 1 | Notebook do modelo (Colab) | [`notebook/manutencao_preditiva.ipynb`](notebook/manutencao_preditiva.ipynb) |
| 2 | Back-end (Flask, modelo embarcado) | [`api/`](api/) |
| 3 | Front-end | [`front/`](front/) |
| 4 | Teste de desempenho do modelo (PyTest) | [`api/tests/test_desempenho_modelo.py`](api/tests/test_desempenho_modelo.py) |
| 5 | Reflexão sobre software seguro | Seção 10.1 do notebook e [abaixo](#segurança) |
| 6 | Vídeo de apresentação (2:21) | YouTube: https://youtu.be/5ZolF6sPfXk e arquivo [`video/mvp-manutencao-preditiva.mp4`](video/mvp-manutencao-preditiva.mp4) |
| 7 | Dataset | [`dados/`](dados/) |

## Resultado

Árvore de classificação (CART, profundidade máxima 5), escolhida entre KNN, árvore, Naive Bayes e SVM, com normalização e padronização em pipelines, validação cruzada estratificada com 10 partições e busca em grade de hiperparâmetros. No conjunto de teste (2.000 registros, 68 falhas):

| Métrica (classe falha) | Valor |
|---|---|
| F1 | 0,903 |
| Recall | 0,824 |
| Precisão | 1,000 |
| Acurácia | 0,994 (a linha de base "nunca falha" tem 0,966) |

## Como executar

Requisitos: Python 3.12.

### Back-end

```bash
cd api
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux e macOS
pip install -r requirements.txt
python app.py
```

A API sobe em http://127.0.0.1:5000. A documentação (Swagger, Redoc ou RapiDoc) abre na raiz.

| Rota | Função |
|---|---|
| `GET /modelo` | Algoritmo, hiperparâmetros e métricas do modelo embarcado |
| `POST /predicao` | Recebe as condições de operação e devolve a classe prevista e a probabilidade de falha |

### Front-end

Com a API rodando, abra `front/index.html` no navegador. Os botões de exemplo preenchem três cenários: operação normal, sobrecarga com ferramenta gasta e dissipação de calor ruim.

### Testes

```bash
cd api
pytest -v
```

São três grupos:

- **Desempenho do modelo** (`test_desempenho_modelo.py`): carrega o modelo e o golden dataset (o conjunto de teste do notebook, nunca visto no treino) e exige F1 ≥ 0,80, recall ≥ 0,75, precisão ≥ 0,80 e acurácia ≥ 0,98 acima da linha de base. Os limites ficam cerca de dois desvios abaixo do F1 médio da validação cruzada (0,89 ± 0,04). Se um modelo novo colocado em `api/modelo/` não atingir os limites, o teste falha e o CI barra a implantação. Trocar o modelo por um Naive Bayes, por exemplo, derruba 4 dos 5 testes.
- **API** (`test_api.py`): técnica funcional, com uma entrada válida por classe de equivalência, uma inválida por vez e os valores limite de cada faixa.
- **Integridade do modelo** (`test_integridade_modelo.py`): um arquivo de modelo alterado é recusado.

O CI (GitHub Actions) roda o flake8 e os testes a cada pull request.

## Segurança

O dataset descreve máquinas, não pessoas. Em um caso real, porém, ele carregaria identificadores de produto e de máquina, o ritmo de produção do cliente e, junto de cada leitura, quem operava a máquina, que é dado pessoal sob a LGPD. Boas práticas aplicadas e propostas:

- **Supressão de identificadores:** `UDI` e `Product ID` foram removidos antes do treino; a matrícula do operador sairia antes de os dados chegarem à equipe de dados.
- **Pseudonimização:** para acompanhar uma máquina no tempo, o identificador real é trocado por um código, e a tabela de correspondência fica à parte, com acesso restrito. Pseudonimizar não é anonimizar: quem tem a tabela reidentifica.
- **Generalização e avaliação do risco de reidentificação:** turno em vez de horário, região em vez de endereço; testar se combinações de atributos apontam um único cliente ou operador antes de compartilhar os dados.
- **Validação de entrada:** a API recusa campo ausente, campo a mais, tipo errado e valor fora da faixa física (HTTP 422).
- **Integridade do modelo:** carregar um pickle executa código, então a aplicação só carrega o `pipeline.pkl` se o hash SHA-256 conferir com `pipeline.sha256`.
- **Erros sem detalhes internos:** a resposta é genérica; o detalhe vai só para o log.
- **Ameaças (STRIDE resumido):** adulteração do modelo (hash), negação de serviço (limite de taxa em produção), exposição de informação na rota `/modelo` e falsificação de quem envia leituras (autenticação e HTTPS em produção).

## Estrutura

```
dados/        dataset AI4I 2020 (cópia do original, com fonte e hash)
notebook/     notebook do modelo, executado
api/          back-end Flask
  modelo/     pipeline.pkl, pipeline.sha256, metadados.json
  tests/      testes PyTest e golden dataset
front/        front-end HTML, CSS e JavaScript
video/        vídeo de apresentação (narração com modelo de voz do autor gerado por IA)
```

## Dataset

Matzka, S. (2020). *AI4I 2020 Predictive Maintenance Dataset*. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/601. Licença CC BY 4.0.
