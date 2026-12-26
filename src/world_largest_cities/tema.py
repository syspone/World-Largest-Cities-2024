"""Aparência dos gráficos no painel escuro.

As funções de graficos.py continuam servindo ao notebook (fundo claro). Aqui
ficam só as trocas de cor e de tamanho que o painel precisa. As cores dos
cartões e da página estão em assets/estilo.css.
"""

from plotly.graph_objects import Figure

COR_CARTAO = "#17181b"  # o mesmo --cartao do estilo.css
COR_TITULO = "#f2f3f5"
COR_TEXTO = "#a9adb5"
COR_GRADE = "rgba(255, 255, 255, 0.08)"

VERDE = "#12a594"
AMBAR = "#d08b1d"
CORES_SENTIDO = {"Cresce": VERDE, "Encolhe": "#e5646e"}

# Mapa: quanto mais gente, mais claro
ESCALA_MAPA = ["#134e4a", "#0f766e", "#12a594", "#5eead4", "#d5fff7"]

# Espaço de cada barra e o que sobra para título e eixo, em pixels
ALTURA_BARRA, ALTURA_FIXA = 26, 130


def vestir(fig: Figure) -> Figure:
    """Troca fundo, letras e grade pelas cores do painel escuro."""
    fig.update_layout(
        # Cor cheia (e não transparente) para a imagem baixada sair legível
        paper_bgcolor=COR_CARTAO,
        plot_bgcolor=COR_CARTAO,
        font={
            "color": COR_TEXTO,
            "family": "Montserrat, Segoe UI, system-ui, sans-serif",
        },
        title_font={"color": COR_TITULO, "size": 14},
        margin={"l": 10, "r": 10, "t": 70, "b": 10},
        hoverlabel={"bgcolor": "#25272c", "font_color": COR_TITULO},
        modebar={"bgcolor": "rgba(0,0,0,0)", "color": COR_TEXTO},
        bargap=0.35,
        barcornerradius=4,
    )
    fig.update_xaxes(gridcolor=COR_GRADE, zerolinecolor=COR_GRADE)
    return fig


def espaco_entre_barras(n_barras: int, altura: int) -> float:
    """Com poucas cidades, aumenta o vão para a barra não virar um bloco."""
    # bargap é a fração vazia de cada faixa; 30 é a grossura máxima em pixels
    return max(0.35, 1 - n_barras * 30 / altura)


def vestir_ranking(
    fig: Figure, cor: str, n_barras: int, folga_letra: float = 0.02
) -> Figure:
    """Barras de uma cor só, com o país escrito ao lado do número."""
    vestir(fig)
    # Com um país só, repetir o nome dele em toda barra não informa nada
    varios_paises = len(fig.data) > 1
    # No px.bar com color="pais", cada série (trace) tem o nome de um país
    for serie in fig.data:
        serie.marker.color = cor
        serie.marker.line.width = 0
        if varios_paises:
            serie.texttemplate = "%{text:.3s} · " + serie.name
        serie.textfont.color = COR_TEXTO
    # O número já está ao lado da barra: a escala embaixo seria repetição
    fig.update_xaxes(visible=False)
    # Folga à direita conforme o nome de país mais comprido, para ele caber
    if varios_paises:
        inicio, fim = fig.layout.xaxis.range
        letras = max(len(serie.name) for serie in fig.data)
        fig.update_xaxes(range=[inicio, fim * (1.1 + folga_letra * letras)])
    fig.update_layout(
        showlegend=False,
        bargap=espaco_entre_barras(n_barras, 200),
        height=max(330, n_barras * ALTURA_BARRA + ALTURA_FIXA),
    )
    return fig


def vestir_crescimento(fig: Figure) -> Figure:
    """Verde para quem cresce, vermelho para quem encolhe."""
    vestir(fig)
    for serie in fig.data:
        serie.marker.color = CORES_SENTIDO[serie.name]
        serie.marker.line.width = 0
    n_barras = sum(len(serie.y) for serie in fig.data)
    fig.update_layout(bargap=espaco_entre_barras(n_barras, 600))
    fig.update_xaxes(title_text="")
    fig.update_yaxes(dtick=1, tickfont_size=11)  # dtick=1: mostra todos os nomes
    # Sem altura fixa: o gráfico ocupa a coluna inteira (ver .preenche no CSS)
    fig.update_layout(height=None)
    return fig


def vestir_mapa(fig: Figure) -> Figure:
    """Mapa em tons de verde sobre o fundo escuro."""
    vestir(fig)
    fig.update_coloraxes(
        colorscale=ESCALA_MAPA,
        colorbar_thickness=8,
        colorbar_title_text="",
        colorbar_outlinewidth=0,
    )
    fig.update_geos(
        projection_type="natural earth",
        bgcolor=COR_CARTAO,
        landcolor="#2b2d32",
        coastlinecolor="#3a3d44",
        showframe=False,
        showlakes=False,
        lataxis_range=[-58, 85],  # corta a Antártida, que não tem cidades
    )
    fig.update_traces(marker_line_color=COR_CARTAO)
    fig.update_layout(height=None)
    return fig
