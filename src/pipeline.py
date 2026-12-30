from datetime import date
from pathlib import Path

import duckdb

from anp import buscar_precos
from bcb import buscar_indicadores
from transformar import conferir_meses, juntar_precos, montar_tabela

PASTA_DADOS = Path("data")
BANCO = PASTA_DADOS / "gold" / "combustivel_macro.duckdb"

MODELO = """
CREATE OR REPLACE TABLE dim_mes AS
SELECT DISTINCT CAST(strftime(mes, '%Y%m') AS INTEGER) AS mes_id,
       CAST(mes AS DATE) AS mes, year(mes) AS ano, month(mes) AS mes_numero
FROM tabela;

CREATE OR REPLACE TABLE fato_indicador AS
SELECT DISTINCT CAST(strftime(mes, '%Y%m') AS INTEGER) AS mes_id, dolar, ipca, indice_ipca
FROM tabela;

CREATE OR REPLACE TABLE fato_combustivel AS
SELECT CAST(strftime(mes, '%Y%m') AS INTEGER) AS mes_id, produto,
       preco, preco_real, coletas, var_preco
FROM tabela;
"""


def main():
    antigos, novos = buscar_precos(PASTA_DADOS)
    precos = juntar_precos(antigos, novos)
    conferir_meses(precos)
    inicio = precos["mes"].min().strftime("%d/%m/%Y")
    print(f"ANP: {precos['coletas'].sum():,} coletas em {precos['mes'].nunique()} meses".replace(",", "."))

    indicadores = buscar_indicadores(inicio, date.today().strftime("%d/%m/%Y"))
    print(f"Banco Central: {len(indicadores)} meses de dólar e IPCA")

    tabela = montar_tabela(precos, indicadores)

    (PASTA_DADOS / "silver").mkdir(parents=True, exist_ok=True)
    tabela.to_parquet(PASTA_DADOS / "silver" / "mensal.parquet", index=False)

    BANCO.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(BANCO)) as con:
        con.register("tabela", tabela)
        con.execute(MODELO)
    print(f"Tabela final: {len(tabela)} linhas, até {tabela['mes'].max():%m/%Y}")
    return tabela


if __name__ == "__main__":
    main()
