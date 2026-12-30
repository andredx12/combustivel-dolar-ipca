"""Junto preços e indicadores e calculo o preço corrigido pela inflação."""
import pandas as pd


def juntar_precos(antigos, novos):
    precos = pd.concat([antigos, novos], ignore_index=True)
    precos["mes"] = pd.to_datetime(precos["mes"])
    if precos.duplicated(["mes", "produto"]).any():
        raise ValueError("As duas fontes da ANP têm o mesmo mês, a média sairia errada")
    return precos.sort_values(["produto", "mes"], ignore_index=True)


def conferir_meses(precos):
    """Paro se faltar algum mês no meio da série de um produto."""
    for produto, grupo in precos.groupby("produto"):
        esperados = pd.date_range(grupo["mes"].min(), grupo["mes"].max(), freq="MS")
        faltando = esperados.difference(grupo["mes"])
        if len(faltando):
            raise ValueError(f"{produto} sem dados em {[m.strftime('%m/%Y') for m in faltando]}")


def calcular_indice(ipca):
    """Transformo a variação mensal em um índice acumulado."""
    return (1 + ipca / 100).cumprod()


def montar_tabela(precos, indicadores):
    indicadores = indicadores.sort_values("mes", ignore_index=True).copy()
    indicadores["indice_ipca"] = calcular_indice(indicadores["ipca"])

    tabela = precos.merge(indicadores, on="mes", how="left", validate="many_to_one")
    # o IPCA sai depois do preço da ANP, então descarto o mês que ainda não tem inflação
    tabela = tabela.dropna(subset=["dolar", "ipca"]).reset_index(drop=True)

    # trago todos os preços para reais do último mês da tabela
    ultimo = tabela.loc[tabela["mes"].idxmax(), "indice_ipca"]
    tabela["preco_real"] = tabela["preco"] * ultimo / tabela["indice_ipca"]

    por_produto = tabela.groupby("produto")
    tabela["var_preco"] = por_produto["preco"].pct_change() * 100
    tabela["var_dolar"] = por_produto["dolar"].pct_change() * 100
    return tabela


def resumir(tabela):
    """Comparo o primeiro e o último mês de cada produto."""
    linhas = []
    for produto, g in tabela.sort_values("mes").groupby("produto"):
        inicio, fim = g.iloc[0], g.iloc[-1]
        linhas.append({
            "produto": produto,
            "preco_inicio": inicio["preco"],
            "preco_fim": fim["preco"],
            "alta_nominal_pct": (fim["preco"] / inicio["preco"] - 1) * 100,
            "alta_real_pct": (fim["preco_real"] / inicio["preco_real"] - 1) * 100,
        })
    return pd.DataFrame(linhas)


def correlacao_defasada(tabela, max_meses=3):
    """Correlaciono a variação do preço com a do dólar no mesmo mês e em meses anteriores."""
    linhas = []
    for produto, g in tabela.sort_values("mes").groupby("produto"):
        for defasagem in range(max_meses + 1):
            pares = pd.DataFrame({
                "preco": g["var_preco"], "dolar": g["var_dolar"].shift(defasagem)
            }).dropna()
            linhas.append({
                "produto": produto,
                "meses_depois": defasagem,
                "correlacao": pares["preco"].corr(pares["dolar"]),
                "pares": len(pares),
            })
    return pd.DataFrame(linhas)
