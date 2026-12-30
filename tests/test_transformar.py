import pandas as pd
import pytest

from transformar import (
    calcular_indice, conferir_meses, correlacao_defasada, juntar_precos, montar_tabela, resumir,
)


def precos(valores, inicio="2024-01-01", produto="GASOLINA"):
    meses = pd.date_range(inicio, periods=len(valores), freq="MS")
    return pd.DataFrame({"mes": meses, "produto": produto, "preco": valores, "coletas": 10})


def indicadores(ipca, dolar=None, inicio="2024-01-01"):
    meses = pd.date_range(inicio, periods=len(ipca), freq="MS")
    return pd.DataFrame({"mes": meses, "dolar": dolar or [5.0] * len(ipca), "ipca": ipca})


def test_indice_acumula_a_inflacao():
    assert calcular_indice(pd.Series([10.0, 10.0])).iloc[-1] == pytest.approx(1.21)


def test_preco_que_sobe_igual_a_inflacao_nao_tem_alta_real():
    tabela = montar_tabela(precos([5.0, 5.5, 6.05]), indicadores([1.0, 10.0, 10.0]))
    resumo = resumir(tabela).iloc[0]
    assert resumo["alta_nominal_pct"] == pytest.approx(21)
    assert resumo["alta_real_pct"] == pytest.approx(0)


def test_ultimo_mes_nao_muda_na_correcao():
    tabela = montar_tabela(precos([5.0, 6.0]), indicadores([1.0, 2.0]))
    assert tabela["preco_real"].iloc[-1] == pytest.approx(6.0)


def test_descarta_mes_sem_ipca():
    tabela = montar_tabela(precos([5.0, 6.0, 7.0]), indicadores([1.0, 1.0]))
    assert len(tabela) == 2


def test_recusa_mes_nas_duas_fontes():
    with pytest.raises(ValueError):
        juntar_precos(precos([5.0]), precos([5.1]))


def test_recusa_buraco_na_serie():
    with pytest.raises(ValueError):
        conferir_meses(precos([5.0, 5.1, 5.2]).drop(index=1))


def test_correlacao_encontra_repasse_no_mes_seguinte():
    # monto um preço que repete a variação do dólar com um mês de atraso
    dolar = [5.0, 5.5, 5.2, 5.9, 5.4, 6.0, 5.8, 6.3]
    preco = [6.0] + [6.0 * d / 5.0 for d in dolar[:-1]]
    tabela = montar_tabela(precos(preco), indicadores([0.0] * 8, dolar))
    corr = correlacao_defasada(tabela).set_index("meses_depois")["correlacao"]
    assert corr[1] == pytest.approx(1)
