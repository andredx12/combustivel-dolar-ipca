import pytest

from bcb import tratar_serie


def test_converte_data_e_valor():
    df = tratar_serie(
        [{"data": "01/02/2024", "valor": "0.83"}, {"data": "01/01/2024", "valor": "0.42"}], "ipca"
    )
    assert list(df["ipca"]) == [0.42, 0.83]
    assert df["mes"].dt.month.tolist() == [1, 2]


def test_recusa_mes_repetido():
    with pytest.raises(ValueError):
        tratar_serie([{"data": "01/01/2024", "valor": "1"}] * 2, "ipca")
