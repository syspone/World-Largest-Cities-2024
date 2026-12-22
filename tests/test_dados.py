"""Testes da leitura e do tratamento dos dados (dados.py)."""

import pytest

from world_largest_cities.dados import COLUNAS, carregar_dados, populacao_por_pais


# Fixture: o pytest roda esta função uma vez só e entrega o resultado
# a todo teste que tiver um parâmetro chamado "df"
@pytest.fixture(scope="module")
def df():
    return carregar_dados()


def test_tem_as_801_cidades(df):
    assert len(df) == 801


def test_colunas_em_portugues(df):
    # Todas as colunas renomeadas existem e nenhum nome original em inglês sobrou
    assert set(COLUNAS.values()) <= set(df.columns)
    assert not set(COLUNAS) & set(df.columns)


def test_sem_valores_vazios(df):
    assert df.isna().sum().sum() == 0


def test_ranking_comeca_em_1_na_maior_cidade(df):
    maior = df.loc[df["ranking"] == 1]
    assert len(maior) == 1
    assert maior["pop_2024"].iloc[0] == df["pop_2024"].max()


def test_variacao_absoluta_bate_com_as_populacoes(df):
    assert (df["variacao_absoluta"] == df["pop_2024"] - df["pop_2023"]).all()


def test_nenhum_nome_de_cidade_repetido(df):
    assert not df["cidade"].duplicated().any()


def test_por_pais_em_ordem_decrescente(df):
    por_pais = populacao_por_pais(df)
    assert por_pais["populacao"].is_monotonic_decreasing


def test_por_pais_soma_a_populacao_toda(df):
    # Agrupar não pode perder nem duplicar ninguém
    assert populacao_por_pais(df)["populacao"].sum() == df["pop_2024"].sum()


def test_congo_com_nome_que_o_mapa_entende(df):
    por_pais = populacao_por_pais(df).set_index("pais")
    assert por_pais.loc["Republic of the Congo", "pais_mapa"] == "Congo"
