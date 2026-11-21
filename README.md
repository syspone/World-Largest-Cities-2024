# World Largest Cities by Population 2024

Análise das maiores cidades do mundo por população em 2024, com pandas e Plotly.

## Estrutura

```
Data/                       # CSV com os dados (fora do git)
main.ipynb                  # notebook de exploração
src/world_largest_cities/   # código do projeto (config.py lê o .env)
tests/                      # testes com pytest
```

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
cp .env.example .env
```

## Como rodar

- Projeto: `python -m world_largest_cities.main` (ou F5 no Antigravity, configuração "World Largest Cities")
- Testes: `pytest`
