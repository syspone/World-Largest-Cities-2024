"""Testes dos gráficos (graficos.py): cada função devolve uma figura com título."""

import pytest
from plotly.graph_objects import Figure

from world_largest_cities.dados import carregar_dados, populacao_por_pais
from world_largest_cities.graficos import (
    grafico_crescimento,
    grafico_mapa_paises,
    grafico_top_cidades,
    grafico_variacao_absoluta,
)


@pytest.fixture(scope="module")
def df():
    return carregar_dados()


# parametrize: o mesmo teste roda 3 vezes, uma para cada função da lista
@pytest.mark.parametrize(
    "funcao", [grafico_top_cidades, grafico_crescimento, grafico_variacao_absoluta]
)
def test_grafico_de_cidades_tem_titulo(df, funcao):
    fig = funcao(df)
    assert isinstance(fig, Figure)
    assert fig.layout.title.text  # título não pode ficar vazio


def test_mapa_tem_titulo_com_o_pais_lider(df):
    fig = grafico_mapa_paises(populacao_por_pais(df))
    assert "China" in fig.layout.title.text


def test_top_cidades_respeita_o_n(df):
    fig = grafico_top_cidades(df, n=5)
    # Cada país vira uma série (trace); somando as barras de todas dá n
    assert sum(len(serie.y) for serie in fig.data) == 5
