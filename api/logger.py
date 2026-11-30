import logging
from pathlib import Path

PASTA_LOG = Path(__file__).parent / "log"
PASTA_LOG.mkdir(exist_ok=True)

logger = logging.getLogger("manutencao_preditiva")
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    arquivo = logging.FileHandler(PASTA_LOG / "api.log", encoding="utf-8")
    arquivo.setFormatter(formato)
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(formato)
    logger.addHandler(arquivo)
    logger.addHandler(console)
