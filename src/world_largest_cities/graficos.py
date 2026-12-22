"""Gráficos Plotly do projeto, usados no notebook e no dashboard."""

import numpy as np
import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure

# Nomes das colunas como aparecem nos gráficos
ROTULOS = {
    "cidade": "",
    "pais": "País",
    "pop_2024": "População (2024)",
    "pop_2023": "População (2023)",
    "crescimento": "Crescimento",
}


def grafico_top_cidades(df: pd.DataFrame, n: int = 15) -> Figure:
    """Barras horizontais com as n maiores cidades em 2024, coloridas por país."""
    top = df.nsmallest(n, "ranking")

    fig = px.bar(
        top,
        x="pop_2024",
        y="cidade",
        orientation="h",
        color="pais",
        text="pop_2024",
        labels=ROTULOS,
        title=f"As {n} maiores cidades do mundo em 2024",
    )
    fig.update_traces(texttemplate="%{text:.3s}", textposition="outside")
    fig.update_yaxes(categoryorder="total ascending")
    fig.update_layout(height=max(400, n * 35), separators=",.")
    return fig


def grafico_mapa_paises(por_pais: pd.DataFrame) -> Figure:
    """Mapa-múndi com a população somada das maiores cidades de cada país."""
    # Primeira linha = país mais populoso (populacao_por_pais já ordena)
    lider = por_pais.iloc[0]
    fatia = lider["populacao"] / por_pais["populacao"].sum()

    # Cor em escala logarítmica: cada passo da escala é 10 vezes mais.
    # Sem isso, a China (545 mi) estica a escala e quase todo o resto fica igual.
    # .assign cria uma cópia com a coluna nova, sem mexer no por_pais original.
    dados = por_pais.assign(log_pop=np.log10(por_pais["populacao"]))

    fig = px.choropleth(
        dados,
        locations="pais_mapa",
        locationmode="country names",
        color="log_pop",  # antes: color="populacao"
        hover_name="pais",
        hover_data={
            "pais_mapa": False,
            "log_pop": False,  # o log é só para a cor, não aparece no hover
            "cidades": True,
            "populacao": ":,.0f",
        },
        color_continuous_scale="Viridis",
        labels={"populacao": "População", "cidades": "Cidades na lista"},
        # Título que já diz a conclusão, calculado a partir dos dados
        title=(
            f"{lider['pais']} concentra {fatia:.0%} "
            "da população das maiores cidades (2024)"
        ),
    )

    # Legenda de cores com números legíveis em vez de 6, 7, 8 (o log)
    fig.update_coloraxes(
        colorbar_title="População",
        colorbar_tickvals=[6, 7, 8],
        colorbar_ticktext=["1 mi", "10 mi", "100 mi"],
    )

    # Gira o mapa para o meridiano de Greenwich (Américas à esquerda)
    fig.update_geos(projection_rotation_lon=0)

    fig.update_layout(height=550, separators=",.")
    return fig


# Seção 2 do notebook: quem mais cresce e quem encolhe
def grafico_crescimento(df: pd.DataFrame, n: int = 10) -> Figure:
    """Barras com as n cidades que mais crescem e as n que mais encolhem."""
    # As n maiores taxas e as n menores, juntas numa tabela só
    extremos = pd.concat(
        [df.nlargest(n, "crescimento"), df.nsmallest(n, "crescimento")]
    )
    # Com poucas cidades, a mesma pode cair nas duas listas: fica uma vez só
    extremos = extremos[~extremos.index.duplicated()]

    # Rótulo da cor: crescimento positivo ou negativo
    extremos = extremos.assign(
        sentido=np.where(extremos["crescimento"] > 0, "Cresce", "Encolhe")
    )

    # Título com a conclusão, calculado dos dados (nada escrito à mão)
    encolhem = df.nsmallest(n, "crescimento")
    eua = (encolhem["pais"] == "United States").sum()
    lider = df.nlargest(1, "crescimento").iloc[0]
    taxa = f"{lider['crescimento']:.1%}".replace(".", ",")  # 5.8% vira 5,8%

    fig = px.bar(
        extremos,
        x="crescimento",
        y="cidade",
        orientation="h",
        color="sentido",
        color_discrete_map={"Cresce": "#2a9d8f", "Encolhe": "#e76f51"},
        hover_data={"pais": True, "pop_2024": ":,.0f", "sentido": False},
        labels=ROTULOS,
        title=(
            f"{lider['cidade']} cresce {taxa} ao ano; "
            f"{eua} das {n} cidades que mais encolhem são dos EUA"
        ),
    )
    fig.update_xaxes(tickformat=".1%")  # 0.0582 vira 5,8%
    fig.update_yaxes(categoryorder="total ascending")
    fig.update_layout(height=max(400, 2 * n * 30), separators=",.", legend_title="")
    return fig


# Seção 3 do notebook: quantas pessoas cada cidade ganhou em um ano
def grafico_variacao_absoluta(df: pd.DataFrame, n: int = 10) -> Figure:
    """Barras com as n cidades que mais ganharam moradores de 2023 para 2024."""
    top = df.nlargest(n, "variacao_absoluta")

    # Título com a conclusão: que fatia do ganho total essas n cidades levaram
    total = df["variacao_absoluta"].sum()  # soma das 801 cidades (perdas incluídas)
    fatia = top["variacao_absoluta"].sum() / total
    total_mi = f"{total / 1e6:.1f}".replace(".", ",")  # 39942748 vira "39,9"

    fig = px.bar(
        top,
        x="variacao_absoluta",
        y="cidade",
        orientation="h",
        color="pais",
        text="variacao_absoluta",
        hover_data={"pop_2024": ":,.0f", "crescimento": ":.1%"},
        labels={**ROTULOS, "variacao_absoluta": "Moradores a mais (2023→2024)"},
        title=(
            f"{n} cidades receberam {fatia:.0%} dos {total_mi} mi "
            "de novos moradores das 801 maiores"
        ),
    )
    fig.update_traces(texttemplate="%{text:.3s}", textposition="outside")
    fig.update_yaxes(categoryorder="total ascending")
    fig.update_layout(height=max(400, n * 40), separators=",.")
    return fig
