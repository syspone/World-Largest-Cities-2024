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

    # Quantas pessoas a cidade ganhou (ou perdeu, se negativo) de 2023 para 2024
    df["variacao_absoluta"] = df["pop_2024"] - df["pop_2023"]

    # Posição de cada cidade no ranking de 2024 (1 = a maior)
    df["ranking"] = df["pop_2024"].rank(ascending=False, method="min").astype(int)
    return df
