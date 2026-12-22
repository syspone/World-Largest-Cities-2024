"""Gráficos Plotly do projeto, usados no notebook e no dashboard."""

import textwrap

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

# Quantas letras cabem em uma linha do título na tela de um celular
LETRAS_POR_LINHA = 38

# Cores que se leem tanto em fundo branco quanto em fundo preto. O modo escuro
# do celular troca o fundo da página, mas não mexe nas letras dos gráficos.
COR_TEXTO = "#757575"
COR_GRADE = "rgba(128, 128, 128, 0.3)"
TRANSPARENTE = "rgba(0, 0, 0, 0)"


def quebrar_titulo(texto: str) -> str:
    """Divide o título em linhas curtas; <br> é a quebra de linha do Plotly."""
    return "<br>".join(textwrap.wrap(texto, LETRAS_POR_LINHA))


def faixa_com_folga(valores: pd.Series) -> list[float]:
    """Início e fim do eixo, com 25% de sobra para o número ao lado da barra."""
    # O zero entra sempre; valores negativos ganham a sobra do lado esquerdo
    return [min(0, valores.min()) * 1.25, max(0, valores.max()) * 1.25]


def ordenar_cidades(fig: Figure, dados: pd.DataFrame, coluna: str) -> None:
    """Põe a maior barra no topo e mostra só as cidades de dados."""
    cidades = dados.sort_values(coluna)["cidade"].tolist()
    # Ao trocar o filtro, o navegador guarda os nomes do gráfico anterior.
    # A lista fixa a ordem, e o range corta o que sobrou fora dela.
    fig.update_yaxes(
        categoryorder="array",
        categoryarray=cidades,
        range=[-0.5, len(cidades) - 0.5],
    )


def ajustar_para_celular(fig: Figure) -> Figure:
    """Deixa o gráfico legível em tela estreita, sem piorar no computador."""
    fig.update_layout(
        # Título quebrado em linhas e encostado na esquerda
        title={
            "text": quebrar_titulo(fig.layout.title.text),
            "x": 0,
            "xref": "container",
            "font_size": 15,
        },
        # Legenda deitada no rodapé: a largura toda fica para as barras
        legend={
            "orientation": "h",
            "yref": "container",
            "y": 0,
            "yanchor": "bottom",
            "x": 0,
        },
        # Margens laterais pequenas; os nomes das cidades abrem o espaço deles
        margin={"l": 10, "r": 10, "t": 90, "b": 10},
        # Arrastar o dedo rola a página, em vez de dar zoom no gráfico
        dragmode=False,
        # Sem fundo próprio: o gráfico assume o fundo da página, claro ou escuro
        font_color=COR_TEXTO,
        title_font_color=COR_TEXTO,
        paper_bgcolor=TRANSPARENTE,
        plot_bgcolor=TRANSPARENTE,
        legend_bgcolor=TRANSPARENTE,
        # Botões de zoom e download no canto do gráfico
        modebar={"bgcolor": TRANSPARENTE, "color": COR_TEXTO},
    )
    fig.update_xaxes(gridcolor=COR_GRADE, zerolinecolor=COR_GRADE)
    return fig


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
    fig.update_xaxes(range=faixa_com_folga(top["pop_2024"]))
    ordenar_cidades(fig, top, "pop_2024")
    fig.update_layout(height=max(400, n * 35), separators=",.")
    return ajustar_para_celular(fig)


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
        # Barra de cores deitada embaixo do mapa, para ele usar a largura toda
        colorbar_orientation="h",
        colorbar_y=-0.05,
        colorbar_yanchor="top",
        colorbar_thickness=15,
        colorbar_tickvals=[6, 7, 8],
        colorbar_ticktext=["1 mi", "10 mi", "100 mi"],
    )

    # Gira o mapa para o meridiano de Greenwich (Américas à esquerda)
    fig.update_geos(
        projection_rotation_lon=0,
        bgcolor=TRANSPARENTE,
        landcolor=COR_GRADE,  # países sem cidade na lista
        coastlinecolor=COR_TEXTO,
        framecolor=COR_TEXTO,
    )
    # Contorno dos países no mesmo cinza, visível nos dois fundos
    fig.update_traces(marker_line_color=COR_TEXTO, marker_line_width=0.5)

    fig.update_layout(height=450, separators=",.")
    return ajustar_para_celular(fig)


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
    ordenar_cidades(fig, extremos, "crescimento")
    fig.update_layout(height=max(400, 2 * n * 30), separators=",.", legend_title="")
    return ajustar_para_celular(fig)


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
    fig.update_xaxes(range=faixa_com_folga(top["variacao_absoluta"]))
    ordenar_cidades(fig, top, "variacao_absoluta")
    fig.update_layout(height=max(400, n * 40), separators=",.")
    return ajustar_para_celular(fig)
