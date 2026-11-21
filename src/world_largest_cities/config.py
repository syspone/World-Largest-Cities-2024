"""Configurações do projeto: caminhos e variáveis do .env."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Raiz do projeto (três níveis acima deste arquivo: src/world_largest_cities/config.py)
RAIZ = Path(__file__).resolve().parents[2]

# Carrega as variáveis do .env da raiz (se existir)
load_dotenv(RAIZ / ".env")

# Pasta dos dados e arquivo CSV principal
PASTA_DADOS = RAIZ / "Data"
ARQUIVO_CSV = PASTA_DADOS / os.getenv(
    "ARQUIVO_CSV", "World Largest Cities by Population 2024.csv"
)
