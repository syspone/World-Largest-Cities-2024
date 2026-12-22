"""Painel Dash das maiores cidades do mundo.

No computador: python -m world_largest_cities.dashboard (ou F5 no Cursor).
Na nuvem (Render): gunicorn world_largest_cities.dashboard:server

O arquivo tem 3 partes, nesta ordem:
  1. Dados      -> o df carregado uma vez, quando o painel sobe
  2. Layout     -> o esqueleto da página: filtros, cartões e gráficos
  3. Callbacks  -> funções que redesenham a página quando um filtro muda
"""

import pandas as pd
from dash import Dash, Input, Output, callback, dcc, html

from world_largest_cities.config import DEBUG
from world_largest_cities.dados import carregar_dados, populacao_por_pais
from world_largest_cities.graficos import (
    grafico_crescimento,
    grafico_mapa_paises,
    grafico_top_cidades,
    grafico_variacao_absoluta,
    quebrar_titulo,
)

# -----------------------------------------------------------------------------
# 1. Dados
# -----------------------------------------------------------------------------
df = carregar_dados()
por_pais = populacao_por_pais(df)
PAISES = sorted(df["pais"].unique())

# -----------------------------------------------------------------------------
# 2. Layout
# -----------------------------------------------------------------------------
app = Dash(__name__, title="Maiores cidades do mundo (2024)")

# O servidor web (Flask) que o gunicorn usa na nuvem
server = app.server


def cartao(titulo: str, id_valor: str) -> html.Div:
    """Caixa com um número em destaque; o callback preenche o valor pelo id."""
    return html.Div(
        [
            html.Div(titulo, style={"fontSize": "14px", "color": "#555"}),
            html.Div(id=id_valor, style={"fontSize": "28px", "fontWeight": "bold"}),
        ],
        style={
            "flex": "1",
            "minWidth": "180px",
            "padding": "16px",
            "border": "1px solid #ddd",
            "borderRadius": "8px",
        },
    )


app.layout = html.Div(
    [
        html.H1("As maiores cidades do mundo em 2024"),
        html.P(
            f"{len(df)} cidades em {len(PAISES)} países · "
            "Fonte: Kaggle (ibrarhussain123), CC0"
        ),
        # Filtros: valem para os cartões e para os três gráficos de barras
        html.Div(
            [
                html.Div(
                    [
                        html.Label("Países", htmlFor="filtro-paises"),
                        dcc.Dropdown(
                            id="filtro-paises",
                            options=PAISES,
                            multi=True,  # permite escolher vários; vazio = todos
                            placeholder="Todos os países",
                            # Textos da lista, que por padrão vêm em inglês
                            labels={
                                "select_all": "Marcar todos",
                                "deselect_all": "Desmarcar todos",
                                "selected_count": "{num_selected} escolhidos",
                                "search": "Buscar",
                                "clear_search": "Limpar busca",
                                "clear_selection": "Limpar seleção",
                                "no_options_found": "Nenhum país encontrado",
                            },
                        ),
                    ],
                    style={"flex": "2", "minWidth": "280px"},
                ),
                html.Div(
                    [
                        html.Label("Quantas cidades mostrar"),
                        dcc.Slider(
                            id="filtro-n",
                            min=5,
                            max=20,
                            step=5,
                            value=10,
                            marks={n: str(n) for n in (5, 10, 15, 20)},
                        ),
                    ],
                    style={"flex": "1", "minWidth": "280px"},
                ),
            ],
            style={"display": "flex", "gap": "24px", "flexWrap": "wrap"},
        ),
        html.Div(
            [
                cartao("Cidades", "total-cidades"),
                cartao("População em 2024", "total-populacao"),
                cartao("Variação de moradores em um ano", "total-variacao"),
                cartao("Crescimento em um ano", "total-crescimento"),
            ],
            style={
                "display": "flex",
                "gap": "16px",
                "flexWrap": "wrap",
                "margin": "24px 0",
            },
        ),
        # Sem figure=: quem desenha estes três é o callback
        dcc.Graph(id="grafico-top"),
        dcc.Graph(id="grafico-crescimento"),
        dcc.Graph(id="grafico-variacao"),
        # O mapa compara todos os países, por isso não muda com os filtros
        dcc.Graph(figure=grafico_mapa_paises(por_pais)),
        html.P(
            "Atenção: a base mistura definições de cidade (Tóquio entra com a "
            "região metropolitana, Nova York só com o município). Os rankings "
            "são um panorama, não uma comparação exata.",
            style={"fontSize": "14px", "color": "#555"},
        ),
    ],
    style={
        "maxWidth": "1100px",
        "margin": "0 auto",
        "padding": "24px",
        "fontFamily": "sans-serif",
    },
)

# -----------------------------------------------------------------------------
# 3. Callbacks
# -----------------------------------------------------------------------------


def filtrar(paises: list[str] | None) -> pd.DataFrame:
    """Só as cidades dos países escolhidos; lista vazia ou None = todas."""
    if not paises:
        return df
    return df[df["pais"].isin(paises)]


def numero_br(texto: str) -> str:
    """Troca a pontuação de número: 1,234.5 vira 1.234,5."""
    return texto.translate(str.maketrans(",.", ".,"))


@callback(
    Output("total-cidades", "children"),
    Output("total-populacao", "children"),
    Output("total-variacao", "children"),
    Output("total-crescimento", "children"),
    Input("filtro-paises", "value"),
)
def atualizar_cartoes(paises):
    """Recalcula os quatro números quando o filtro de países muda."""
    dados = filtrar(paises)
    pop_2023, pop_2024 = dados["pop_2023"].sum(), dados["pop_2024"].sum()
    return (
        str(len(dados)),
        numero_br(f"{pop_2024 / 1e6:,.1f} mi"),
        numero_br(f"{pop_2024 - pop_2023:+,}"),
        numero_br(f"{pop_2024 / pop_2023 - 1:+.2%}"),
    )


@callback(
    Output("grafico-top", "figure"),
    Output("grafico-crescimento", "figure"),
    Output("grafico-variacao", "figure"),
    Input("filtro-paises", "value"),
    Input("filtro-n", "value"),
)
def atualizar_graficos(paises, n):
    """Redesenha os três gráficos quando qualquer um dos filtros muda."""
    dados = filtrar(paises)
    top = grafico_top_cidades(dados, n)
    crescimento = grafico_crescimento(dados, n)
    variacao = grafico_variacao_absoluta(dados, n)

    # Os títulos de graficos.py falam do mundo todo; com filtro, deixam de valer
    if paises:
        # title_text troca só o texto e mantém a posição e o tamanho da letra
        top.update_layout(
            title_text=quebrar_titulo("Maiores cidades dos países escolhidos em 2024")
        )
        crescimento.update_layout(
            title_text=quebrar_titulo(
                "Maiores e menores taxas de crescimento dos países escolhidos"
            )
        )
        variacao.update_layout(
            title_text=quebrar_titulo(
                "Maiores variações de moradores dos países escolhidos"
            )
        )
    return top, crescimento, variacao


def main() -> None:
    """Sobe o servidor de desenvolvimento em http://127.0.0.1:8050."""
    app.run(debug=DEBUG)


if __name__ == "__main__":
    main()
