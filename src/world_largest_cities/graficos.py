"""Gráficos Plotly do projeto, usados no notebook e no dashboard."""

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
