"""Busco as séries do Banco Central pela API do SGS."""
import time

import pandas as pd
import requests

URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
SERIES = {
    "dolar": 3698,  # dólar comercial de venda, média do mês
    "ipca": 433,  # variação do IPCA no mês, em %
}


def buscar_serie(codigo, inicio, fim, tentativas=4):
    parametros = {"formato": "json", "dataInicial": inicio, "dataFinal": fim}
    for tentativa in range(1, tentativas + 1):
        try:
            resposta = requests.get(URL.format(codigo=codigo), params=parametros, timeout=30)
            resposta.raise_for_status()
            return resposta.json()
        except (requests.RequestException, ValueError):
            # a API às vezes oscila, então espero um pouco mais a cada tentativa
            if tentativa == tentativas:
                raise
            time.sleep(2**tentativa)


def tratar_serie(registros, nome):
    df = pd.DataFrame(registros)
    df["mes"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df[nome] = pd.to_numeric(df["valor"])
    if df["mes"].duplicated().any() or df[nome].isna().any():
        raise ValueError(f"A série {nome} veio com mês repetido ou valor vazio")
    return df[["mes", nome]].sort_values("mes", ignore_index=True)


def buscar_indicadores(inicio, fim):
    dolar, ipca = (
        tratar_serie(buscar_serie(codigo, inicio, fim), nome)
        for nome, codigo in SERIES.items()
    )
    # outer para eu perceber se uma série tiver um mês que a outra não tem
    return dolar.merge(ipca, on="mes", how="outer")
