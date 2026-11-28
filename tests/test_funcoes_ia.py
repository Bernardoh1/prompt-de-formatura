"""Testes das regras do jogo Prompt de Formatura (src/funcoes.py e src/eventos.py)."""
import pytest

from src.eventos import ESCOLHAS
from src.funcoes import aplicar_escolha, calcular_final


def novo_estado():
    """Estado inicial de uma partida."""
    return {"nota": 70, "conhecimento": 0, "dependencia": 0}


# ---------- aplicar_escolha ----------

def test_sem_ia_aumenta_nota_e_conhecimento():
    estado = novo_estado()
    aplicar_escolha(estado, 0, ia_erra=True)
    assert estado == {"nota": 75, "conhecimento": 3, "dependencia": 0}


@pytest.mark.parametrize("ia_erra", [True, False])
def test_usar_ia_e_conferir_nao_gera_dependencia(ia_erra):
    estado = novo_estado()
    aplicar_escolha(estado, 1, ia_erra=ia_erra)
    assert estado == {"nota": 78, "conhecimento": 3, "dependencia": 0}


def test_copiar_quando_a_ia_erra_derruba_a_nota():
    estado = novo_estado()
    aplicar_escolha(estado, 2, ia_erra=True)
    assert estado == {"nota": 60, "conhecimento": 0, "dependencia": 2}


def test_copiar_quando_a_ia_acerta_ainda_gera_dependencia():
    estado = novo_estado()
    aplicar_escolha(estado, 2, ia_erra=False)
    assert estado == {"nota": 80, "conhecimento": 0, "dependencia": 2}


def test_nota_nao_passa_de_100():
    estado = {"nota": 98, "conhecimento": 0, "dependencia": 0}
    aplicar_escolha(estado, 2, ia_erra=False)
    assert estado["nota"] == 100


def test_nota_nao_fica_abaixo_de_zero():
    estado = {"nota": 5, "conhecimento": 0, "dependencia": 0}
    aplicar_escolha(estado, 2, ia_erra=True)
    assert estado["nota"] == 0


@pytest.mark.parametrize("opcao", [0, 1, 2])
def test_aplicar_escolha_devolve_mensagem(opcao):
    mensagem = aplicar_escolha(novo_estado(), opcao, ia_erra=True)
    assert isinstance(mensagem, str) and mensagem != ""


# ---------- calcular_final ----------

@pytest.mark.parametrize(
    "nota, dependencia, inicio_esperado",
    [
        (70, 0, "Final bom"),
        (70, 1, "Final bom"),
        (70, 2, "Final intermediário"),
        (60, 3, "Final intermediário"),
        (70, 4, "Final ruim"),
        (40, 0, "Final ruim"),
        (49, 0, "Final ruim"),
        (50, 0, "Final bom"),
    ],
)
def test_calcular_final(nota, dependencia, inicio_esperado):
    estado = {"nota": nota, "conhecimento": 0, "dependencia": dependencia}
    assert calcular_final(estado).startswith(inicio_esperado)


# ---------- partidas completas (usa as situações reais do jogo) ----------

def jogar(opcoes):
    estado = novo_estado()
    for opcao, situacao in zip(opcoes, ESCOLHAS):
        aplicar_escolha(estado, opcao, situacao["ia_erra"])
    return estado


def test_partida_sem_ia_termina_bem():
    assert calcular_final(jogar([0] * len(ESCOLHAS))).startswith("Final bom")


def test_partida_conferindo_tudo_termina_bem():
    assert calcular_final(jogar([1] * len(ESCOLHAS))).startswith("Final bom")


def test_partida_copiando_tudo_termina_mal():
    estado = jogar([2] * len(ESCOLHAS))
    assert estado["dependencia"] == 2 * len(ESCOLHAS)
    assert calcular_final(estado).startswith("Final ruim")


def test_copiar_uma_vez_da_final_intermediario():
    opcoes = [1] * len(ESCOLHAS)
    opcoes[0] = 2
    assert calcular_final(jogar(opcoes)).startswith("Final intermediário")


def test_copiar_duas_vezes_da_final_ruim():
    opcoes = [1] * len(ESCOLHAS)
    opcoes[0] = 2
    opcoes[1] = 2
    assert calcular_final(jogar(opcoes)).startswith("Final ruim")


def test_cada_situacao_tem_tres_opcoes():
    for situacao in ESCOLHAS:
        assert len(situacao["opcoes"]) == 3


def test_posicao_dos_pontos_de_escolha_cabe_na_tela():
    for situacao in ESCOLHAS:
        assert 0.0 <= situacao["x_rel"] <= 0.9