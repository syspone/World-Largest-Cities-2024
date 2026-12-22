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

# Países cujo nome no CSV o mapa do Plotly entende errado.
# "Republic of the Congo" (Brazzaville) é lido como a RD do Congo (Kinshasa);
# o Plotly só reconhece o Congo-Brazzaville pelo nome "Congo".
NOMES_NO_MAPA = {
    "Republic of the Congo": "Congo",
}


def carregar_dados() -> pd.DataFrame:
    """Lê o CSV, renomeia as colunas e devolve o DataFrame pronto."""
    df = pd.read_csv(ARQUIVO_CSV, index_col=0)
    df = df.rename(columns=COLUNAS)

    # Quantas pessoas a cidade ganhou (ou perdeu, se negativo) de 2023 para 2024
    df["variacao_absoluta"] = df["pop_2024"] - df["pop_2023"]

    # Posição de cada cidade no ranking de 2024 (1 = a maior)
    df["ranking"] = df["pop_2024"].rank(ascending=False, method="min").astype(int)

    # Nomes repetidos (Hyderabad, San Jose, Valencia, Suzhou) viram uma barra só
    # nos gráficos do Plotly. Para separar, acrescenta o país ao nome...
    repetido = df["cidade"].duplicated(keep=False)
    df.loc[repetido, "cidade"] = df["cidade"] + " (" + df["pais"] + ")"

    # ...e, se ainda repetir (as duas Suzhou são da China), a posição no ranking
    repetido = df["cidade"].duplicated(keep=False)
    df.loc[repetido, "cidade"] = df["cidade"] + " nº " + df["ranking"].astype(str)
    return df


# Agregação por país (sai da célula 4.2 do notebook)
def populacao_por_pais(df: pd.DataFrame) -> pd.DataFrame:
    """Soma a população das cidades de cada país, da maior para a menor."""
    por_pais = df.groupby("pais", as_index=False).agg(
        populacao=("pop_2024", "sum"),
        cidades=("cidade", "count"),
    )

    por_pais["pais_mapa"] = por_pais["pais"].replace(NOMES_NO_MAPA)

    # Ordena do país mais populoso para o menos populoso (cumpre a docstring)
    por_pais = por_pais.sort_values("populacao", ascending=False)

    # Devolve o resultado para quem chamou a função
    return por_pais
