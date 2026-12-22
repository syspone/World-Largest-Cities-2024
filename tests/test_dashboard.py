"""Testes do painel (dashboard.py): filtros e callbacks."""

from world_largest_cities.dashboard import (
    atualizar_cartoes,
    atualizar_graficos,
    df,
    filtrar,
)


def test_sem_filtro_mostra_todas_as_cidades():
    assert len(filtrar(None)) == len(filtrar([])) == len(df)


def test_filtro_deixa_so_o_pais_escolhido():
    assert set(filtrar(["Brazil"])["pais"]) == {"Brazil"}


def test_cartoes_do_brasil():
    cidades, populacao, _, _ = atualizar_cartoes(["Brazil"])
    assert cidades == "28"
    assert populacao == "98,8 mi"


def test_titulo_do_mundo_nao_aparece_com_filtro():
    for fig in atualizar_graficos(["Brazil"], 5):
        assert "países escolhidos" in fig.layout.title.text


def test_pais_com_uma_cidade_nao_repete_barra():
    # Com poucas cidades, a mesma pode estar entre as que mais e menos crescem
    pais = df["pais"].value_counts().idxmin()
    _, crescimento, _ = atualizar_graficos([pais], 10)
    assert sum(len(serie.y) for serie in crescimento.data) == 1
