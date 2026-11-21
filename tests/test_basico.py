"""Testes básicos: o pacote importa e o CSV está no lugar."""

from world_largest_cities import config


def test_csv_existe():
    assert config.ARQUIVO_CSV.exists()
