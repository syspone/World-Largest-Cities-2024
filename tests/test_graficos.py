"""Testes dos gráficos (graficos.py): cada função devolve uma figura com título."""

import pandas as pd
import pytest
from plotly.graph_objects import Figure

from world_largest_cities.dados import carregar_dados, populacao_por_pais
from world_largest_cities.graficos import (
    LETRAS_POR_LINHA,
    faixa_com_folga,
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


@pytest.mark.parametrize(
    "funcao", [grafico_top_cidades, grafico_crescimento, grafico_variacao_absoluta]
)
@pytest.mark.parametrize("n", [5, 10, 15, 20])
def test_titulo_cabe_no_celular(df, funcao, n):
    linhas = funcao(df, n).layout.title.text.split("<br>")
    assert max(len(linha) for linha in linhas) <= LETRAS_POR_LINHA


def test_faixa_do_eixo_inclui_o_zero_e_a_folga():
    assert faixa_com_folga(pd.Series([40, 100])) == [0, 125]
    assert faixa_com_folga(pd.Series([-100, -40])) == [-125, 0]


def test_eixo_mostra_so_as_cidades_do_grafico(df):
    # Maior no topo (fim da lista) e espaço exato para as 5 barras
    eixo = grafico_top_cidades(df, n=5).layout.yaxis
    assert eixo.categoryarray[-1] == "Tokyo"
    assert eixo.range == (-0.5, 4.5)
