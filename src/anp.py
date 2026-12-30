"""Calculo o preço médio mensal a partir dos meus dois projetos com dados da ANP."""
from pathlib import Path

import duckdb
import kagglehub
import requests

# 2024 e 2025: dataset que publiquei no Kaggle (brazil-fuel-data-pipeline)
DATASET = "andeklekkdk/brazil-fuel-prices-star-schema-anp-2024-2025"
# 2026: banco que o anp-incremental atualiza toda semana
BANCO_2026 = (
    "https://github.com/andredx12/anp-incremental/releases/download/dados/combustiveis.duckdb"
)
PRODUTOS = ("GASOLINA", "ETANOL", "DIESEL S10")

CONSULTA = """
    SELECT make_date(t.ano, t.mes, 1) AS mes,
           p.produto,
           avg(f.valor_venda)         AS preco,
           count(*)                   AS coletas
    FROM {fato} f
    JOIN {tempo} t USING (tempo_id)
    JOIN {produto} p USING (produto_id)
    WHERE p.produto IN {produtos}
    GROUP BY ALL
"""


def baixar_banco(destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    resposta = requests.get(BANCO_2026, timeout=120)
    resposta.raise_for_status()
    destino.write_bytes(resposta.content)
    return destino


def media_mensal(con, fato, tempo, produto):
    return con.execute(
        CONSULTA.format(fato=fato, tempo=tempo, produto=produto, produtos=PRODUTOS)
    ).df()


def ler_parquets(pasta):
    pasta = Path(pasta)
    return media_mensal(
        duckdb.connect(),
        *(f"read_parquet('{next(pasta.rglob(nome))}')"
          for nome in ("fato_preco.parquet", "dim_tempo.parquet", "dim_produto.parquet")),
    )


def ler_banco(caminho):
    with duckdb.connect(str(caminho), read_only=True) as con:
        return media_mensal(con, "fato_preco", "dim_tempo", "dim_produto")


def buscar_precos(pasta_dados):
    antigos = ler_parquets(kagglehub.dataset_download(DATASET))
    novos = ler_banco(baixar_banco(Path(pasta_dados) / "raw" / "combustiveis.duckdb"))
    return antigos, novos
