"""Testes da pontuação final e do recorde (src/recorde.py)."""
import os
import tempfile

from src.recorde import calcular_pontuacao, ler_recorde, salvar_recorde


def test_pontuacao_usa_nota_conhecimento_e_dependencia():
    estado = {"nota": 80, "conhecimento": 6, "dependencia": 2}
    assert calcular_pontuacao(estado) == 80 + 30 - 6


def test_pontuacao_nunca_fica_negativa():
    estado = {"nota": 0, "conhecimento": 0, "dependencia": 14}
    assert calcular_pontuacao(estado) == 0


def test_ler_recorde_de_arquivo_inexistente_devolve_zero():
    with tempfile.TemporaryDirectory() as pasta:
        assert ler_recorde(os.path.join(pasta, "nao_existe.txt")) == 0


def test_ler_recorde_de_arquivo_invalido_devolve_zero():
    with tempfile.TemporaryDirectory() as pasta:
        caminho = os.path.join(pasta, "recorde.txt")
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write("abc")
        assert ler_recorde(caminho) == 0


def test_salvar_e_ler_recorde():
    with tempfile.TemporaryDirectory() as pasta:
        caminho = os.path.join(pasta, "recorde.txt")
        salvar_recorde(caminho, 150)
        assert ler_recorde(caminho) == 150


def test_salvar_recorde_cria_a_pasta_se_nao_existir():
    with tempfile.TemporaryDirectory() as pasta:
        caminho = os.path.join(pasta, "dados", "recorde.txt")
        salvar_recorde(caminho, 90)
        assert ler_recorde(caminho) == 90