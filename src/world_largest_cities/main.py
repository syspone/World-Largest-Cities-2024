"""Ponto de entrada do projeto (python -m world_largest_cities.main).

Mostra no terminal um resumo dos dados, sem precisar abrir o notebook.
"""

from world_largest_cities.dados import carregar_dados, populacao_por_pais


def main() -> None:
    df = carregar_dados()
    por_pais = populacao_por_pais(df)

    print(f"{len(df)} cidades em {len(por_pais)} países")
    bilhoes = f"{df['pop_2024'].sum() / 1e9:.2f}".replace(".", ",")  # 2.13 vira 2,13
    print(f"População somada em 2024: {bilhoes} bilhões\n")

    print("As 5 maiores cidades:")
    for linha in df.nsmallest(5, "ranking").itertuples():
        pop = f"{linha.pop_2024:,}".replace(",", ".")  # 37,115,035 vira 37.115.035
        print(f"  {linha.ranking}. {linha.cidade} ({linha.pais}): {pop}")

    print(f"\nCidades que encolheram: {(df['crescimento'] < 0).sum()}")


if __name__ == "__main__":
    main()
