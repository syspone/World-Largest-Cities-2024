# As maiores cidades do mundo em 2024

Análise da população das 801 maiores cidades do mundo (2023 e 2024), com pandas,
Plotly e um painel interativo em Dash.

**Painel no ar:** <https://world-largest-cities-2024.onrender.com>
(no plano gratuito, a primeira abertura pode levar cerca de um minuto)

[![Painel interativo com filtros, números principais e gráficos das maiores cidades](docs/painel.png)](https://world-largest-cities-2024.onrender.com)

## Principais achados

- **Concentração:** a China tem 26% da população das 801 cidades, a Índia 12% e o
  Brasil 5% (3º lugar, com 28 cidades).
- **Megacidades são raras:** só 9 cidades passam de 20 milhões de habitantes, e as 10
  maiores somam 12% do total.
- **A África cresce mais rápido:** 16 das 20 maiores taxas de crescimento são de
  cidades africanas, lideradas por Bujumbura (Burundi), com 5,8% em um ano.
- **A Ásia ganha mais gente:** das 39,9 milhões de pessoas a mais em um ano, China
  (30%) e Índia (16%) levam quase metade.
- **33 cidades encolheram**, a maioria no Japão, nos EUA, na Rússia e na Ucrânia.

### Limitações dos dados

- A base mistura definições de cidade: Tóquio entra com a região metropolitana
  (37 milhões) e Nova York só com o município (7,9 milhões). Os rankings servem
  como panorama, não como comparação exata.
- Nomes repetidos (Hyderabad, San Jose, Valencia, Suzhou) recebem o país e, se
  preciso, a posição no ranking, para não se misturarem nos gráficos.

## Dados

[World Largest Cities by Population 2024](https://www.kaggle.com/datasets/ibrarhussain123/world-largest-cities-by-population-2024),
publicado no Kaggle por ibrarhussain123, licença CC0 (domínio público).
O CSV está em `Data/`.

## Estrutura

```
Data/                       # CSV com os dados
main.ipynb                  # notebook com a análise completa
src/world_largest_cities/
    config.py               # caminhos e variáveis do .env
    dados.py                # leitura e tratamento dos dados
    graficos.py             # gráficos Plotly (notebook e painel)
    dashboard.py            # painel Dash
    main.py                 # resumo dos dados no terminal
tests/                      # testes com pytest
requirements.txt            # dependências do painel (produção)
requirements-dev.txt        # + notebook, testes e ruff
```

## Como rodar

```bash
git clone https://github.com/syspone/World-Largest-Cities-2024.git
cd World-Largest-Cities-2024
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

- **Painel:** `python -m world_largest_cities.dashboard` e abrir http://127.0.0.1:8050
  (no Cursor/VS Code: F5 com a configuração "Painel World Largest Cities")
- **Resumo no terminal:** `python -m world_largest_cities.main`
- **Notebook:** abrir `main.ipynb` e escolher o interpretador do `.venv`
- **Testes:** `pytest`
- **Estilo do código:** `ruff check .`

## Publicação

O painel roda no [Render](https://render.com) com:

- **Build:** `pip install -r requirements.txt`
- **Início:** `gunicorn world_largest_cities.dashboard:server`

## Licença

Código sob a licença MIT (veja `LICENSE`). Dados sob CC0.
