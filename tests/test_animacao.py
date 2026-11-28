"""Testes da escolha do quadro de animação (src/animacao.py)."""
import pytest

from src.animacao import CICLO_ANDANDO, QUADROS_ESTUDANTE, escolher_indice

DIRECOES = ["baixo", "cima", "esquerda", "direita"]


def quadros_da_direcao(direcao):
    """Quantos quadros existem para a direção (esquerda e direita usam 'lado')."""
    return QUADROS_ESTUDANTE["lado" if direcao in ("esquerda", "direita") else direcao]


@pytest.mark.parametrize("direcao", DIRECOES)
def test_parada_usa_sempre_o_primeiro_quadro(direcao):
    for tempo in (0, 130, 999, 5000):
        assert escolher_indice(direcao, False, tempo) == 0


def test_andando_para_baixo_percorre_o_ciclo():
    indices = [escolher_indice("baixo", True, t * 130) for t in range(4)]
    assert indices == [0, 1, 0, 2]


def test_ciclo_recomeca_depois_do_ultimo_quadro():
    assert escolher_indice("baixo", True, 4 * 130) == escolher_indice("baixo", True, 0)


def test_quadro_nao_muda_dentro_do_mesmo_intervalo():
    assert escolher_indice("esquerda", True, 130) == escolher_indice("esquerda", True, 259)


def test_esquerda_e_direita_usam_o_mesmo_ciclo():
    assert CICLO_ANDANDO["esquerda"] == CICLO_ANDANDO["direita"]


@pytest.mark.parametrize("direcao", DIRECOES)
def test_indices_do_ciclo_existem_nos_quadros(direcao):
    assert max(CICLO_ANDANDO[direcao]) < quadros_da_direcao(direcao)
    assert min(CICLO_ANDANDO[direcao]) >= 0