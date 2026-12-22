"""Painel Dash das maiores cidades do mundo.

No computador: python -m world_largest_cities.dashboard (ou F5 no Cursor).
Na nuvem (Render): gunicorn world_largest_cities.dashboard:server
"""

from dash import Dash, dcc, html

from world_largest_cities.config import DEBUG
from world_largest_cities.dados import carregar_dados, populacao_por_pais
from world_largest_cities.graficos import (
    grafico_crescimento,
    grafico_mapa_paises,
    grafico_top_cidades,
    grafico_variacao_absoluta,
)

# 1) Dados: carregados uma vez só, quando o painel sobe
df = carregar_dados()
por_pais = populacao_por_pais(df)

# 2) O aplicativo Dash
app = Dash(__name__, title="Maiores cidades do mundo (2024)")

# O servidor web (Flask) que fica por baixo do Dash. É ele que o gunicorn
# procura quando recebe "world_largest_cities.dashboard:server"
server = app.server

# 3) Layout: o que aparece na página, de cima para baixo
app.layout = html.Div(
    [
        html.H1("As maiores cidades do mundo em 2024"),
        html.P(
            f"{len(df)} cidades em {len(por_pais)} países · "
            "Fonte: Kaggle (ibrarhussain123), CC0"
        ),
        # Gráficos empilhados, na mesma ordem das seções do notebook
        dcc.Graph(figure=grafico_top_cidades(df)),
        dcc.Graph(figure=grafico_mapa_paises(por_pais)),
        dcc.Graph(figure=grafico_crescimento(df)),
        dcc.Graph(figure=grafico_variacao_absoluta(df)),
        html.P(
            "Atenção: a base mistura definições de cidade (Tóquio entra com a "
            "região metropolitana, Nova York só com o município). Os rankings "
            "são um panorama, não uma comparação exata.",
            style={"fontSize": "14px", "color": "#555"},
        ),
    ],
    style={"fontFamily": "sans-serif", "padding": "24px"},
)


def main() -> None:
    """Sobe o servidor de desenvolvimento em http://127.0.0.1:8050."""
    app.run(debug=DEBUG)


if __name__ == "__main__":
    main()
