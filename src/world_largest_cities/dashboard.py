"""Painel Dash das maiores cidades do mundo.

No computador: python -m world_largest_cities.dashboard (ou F5 no Cursor).
Na nuvem (Render): gunicorn world_largest_cities.dashboard:server

O arquivo tem 3 partes, nesta ordem:
  1. Dados      -> o df carregado uma vez, quando o painel sobe
  2. Layout     -> o esqueleto da página: filtros, cartões e gráficos
  3. Callbacks  -> funções que redesenham a página quando um filtro muda

As cores, os tamanhos e o destaque ao passar o mouse estão em assets/estilo.css
(o Dash carrega sozinho tudo o que está na pasta assets).
"""

import pandas as pd
from dash import Dash, Input, Output, State, callback, dcc, html

from world_largest_cities.config import DEBUG
from world_largest_cities.dados import carregar_dados, populacao_por_pais
from world_largest_cities.graficos import (
    grafico_crescimento,
    grafico_mapa_paises,
    grafico_top_cidades,
    grafico_variacao_absoluta,
    quebrar_titulo,
)
from world_largest_cities.tema import (
    AMBAR,
    VERDE,
    vestir_crescimento,
    vestir_mapa,
    vestir_ranking,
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
app = Dash(
    __name__,
    title="Maiores cidades do mundo (2024)",
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        # Avisa o celular que a página já é escura, para ele não trocar as cores
        {"name": "color-scheme", "content": "dark"},
    ],
)

# O servidor web (Flask) que o gunicorn usa na nuvem
server = app.server

# Barra dos gráficos: só o botão de baixar a imagem
CONFIG_GRAFICO = {"displaylogo": False, "modeBarButtons": [["toImage"]]}


def icone(nome: str) -> html.Img:
    """Desenho da pasta assets/icones (alt vazio: é só decoração)."""
    return html.Img(src=app.get_asset_url(f"icones/{nome}.svg"), alt="")


def cartao(titulo: str, id_valor: str, nome_icone: str, cor: str) -> html.Div:
    """Caixa com um número em destaque; o callback preenche o valor pelo id."""
    return html.Div(
        [
            html.Div(icone(nome_icone), className="cartao-icone"),
            html.Div(
                [
                    html.Div(titulo, className="cartao-titulo"),
                    html.Div(id=id_valor, className="cartao-valor"),
                ]
            ),
        ],
        # A classe "ambar", "verde"... define a cor do ícone e do brilho no CSS
        className=f"cartao cartao-numero {cor}",
    )


def cartao_grafico(etiqueta: str, area: str, grafico: dcc.Graph) -> html.Div:
    """Caixa de um gráfico; area é o lugar dela na grade (grid-area do CSS)."""
    return html.Div(
        [html.Div(etiqueta, className="etiqueta"), grafico],
        className=f"cartao cartao-grafico area-{area}",
    )


barra_lateral = html.Nav(
    [
        html.Button(
            icone("inicio"),
            id="botao-inicio",
            title="Início: limpa os filtros",
            **{"aria-label": "Início: limpa os filtros"},
        ),
        html.Button(
            icone("filtro"),
            id="botao-filtro",
            title="Mostrar ou esconder os filtros",
            **{"aria-label": "Mostrar ou esconder os filtros"},
        ),
        html.Div(icone("logo"), className="logo"),
    ],
    className="barra-lateral",
)

# Filtros: valem para os cartões e para os três gráficos de barras
filtros = html.Div(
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
            className="filtro-paises",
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
            className="filtro-n",
        ),
    ],
    id="filtros",
    className="filtros escondido",
)

app.layout = html.Div(
    [
        barra_lateral,
        html.Main(
            [
                html.H1("As maiores cidades do mundo em 2024"),
                html.P(
                    f"{len(df)} cidades em {len(PAISES)} países · "
                    "Fonte: Kaggle (ibrarhussain123), CC0",
                    className="nota",
                ),
                filtros,
                html.Div(
                    [
                        cartao("Cidades", "total-cidades", "cidades", "ambar"),
                        cartao(
                            "População em 2024", "total-populacao", "pessoas", "verde"
                        ),
                        cartao(
                            "Moradores a mais em um ano",
                            "total-variacao",
                            "variacao",
                            "rosa",
                        ),
                        cartao(
                            "Crescimento em um ano",
                            "total-crescimento",
                            "crescimento",
                            "roxo",
                        ),
                    ],
                    className="numeros",
                ),
                html.Div(
                    [
                        # Sem figure=: quem desenha estes três é o callback
                        cartao_grafico(
                            "Maiores cidades",
                            "top",
                            dcc.Graph(id="grafico-top", config=CONFIG_GRAFICO),
                        ),
                        cartao_grafico(
                            "Quem cresce e quem encolhe",
                            "crescimento",
                            dcc.Graph(
                                id="grafico-crescimento",
                                config=CONFIG_GRAFICO,
                                responsive=True,
                                className="preenche",
                            ),
                        ),
                        # O mapa compara todos os países: não muda com os filtros
                        cartao_grafico(
                            "População por país",
                            "mapa",
                            dcc.Graph(
                                figure=vestir_mapa(grafico_mapa_paises(por_pais)),
                                config=CONFIG_GRAFICO,
                                responsive=True,
                                className="preenche",
                            ),
                        ),
                        cartao_grafico(
                            "Novos moradores",
                            "variacao",
                            dcc.Graph(id="grafico-variacao", config=CONFIG_GRAFICO),
                        ),
                    ],
                    className="graficos",
                ),
                html.P(
                    "Atenção: a base mistura definições de cidade (Tóquio entra com a "
                    "região metropolitana, Nova York só com o município). Os rankings "
                    "são um panorama, não uma comparação exata.",
                    className="nota",
                ),
                # Assinatura: target="_blank" abre o link em outra aba
                html.Footer(
                    [
                        html.A(
                            "SYSPONE",
                            href="https://github.com/syspone",
                            target="_blank",
                            className="marca",
                        ),
                        html.Span(
                            [
                                "Criado por ",
                                html.A(
                                    "@cristian_souzaac",
                                    href="https://www.instagram.com/cristian_souzaac/",
                                    target="_blank",
                                ),
                            ]
                        ),
                    ],
                    className="rodape",
                ),
            ]
        ),
    ],
    className="pagina",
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
    return (
        vestir_ranking(top, VERDE, min(n, len(dados))),
        vestir_crescimento(crescimento),
        # Cartão estreito: reserva mais espaço para cada letra do país
        vestir_ranking(variacao, AMBAR, min(n, len(dados)), folga_letra=0.05),
    )


@callback(
    Output("filtros", "className"),
    Input("botao-filtro", "n_clicks"),
    State("filtros", "className"),
    prevent_initial_call=True,
)
def mostrar_filtros(_, classe):
    """O funil abre os filtros; clicado de novo, esconde."""
    return "filtros" if "escondido" in classe else "filtros escondido"


@callback(
    Output("filtro-paises", "value"),
    Output("filtro-n", "value"),
    Input("botao-inicio", "n_clicks"),
    prevent_initial_call=True,
)
def limpar_filtros(_):
    """A casinha volta o painel ao começo: todos os países, 10 cidades."""
    return None, 10


def main() -> None:
    """Sobe o servidor de desenvolvimento em http://127.0.0.1:8050."""
    app.run(debug=DEBUG)


if __name__ == "__main__":
    main()
