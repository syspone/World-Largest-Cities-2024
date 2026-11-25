"""Leitura e tratamento dos dados das maiores cidades do mundo."""

import pandas as pd

from world_largest_cities.config import ARQUIVO_CSV

# Nomes originais do CSV → nomes usados no projeto

COLUNAS = {
    "City": "cidade",
    "Country": "pais",
    "Population (2024)": "pop_2024",
    "Population (2023)": "pop_2023",
    "Growth Rate": "crescimento",
}


def carregar_dados() -> pd.DataFrame:
    """Lê o CSV, renomeia as colunas e devolve o DataFrame pronto."""
    df = pd.read_csv(ARQUIVO_CSV, index_col=0)
    df = df.rename(columns=COLUNAS)

    df["variacao_absoluta"] = df["pop_2024"] - df["pop_2023"]
    return df
