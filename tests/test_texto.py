"""Testes da quebra de texto (src/texto.py)."""
from src.texto import quebrar_texto


def medir(texto):
    """Cada caractere vale 10 pixels."""
    return len(texto) * 10


def test_texto_curto_fica_em_uma_linha():
    assert quebrar_texto("oi tudo bem", 200, medir) == ["oi tudo bem"]


def test_texto_longo_e_dividido_sem_passar_do_limite():
    linhas = quebrar_texto("uma frase bem longa para dividir em linhas", 150, medir)
    assert len(linhas) > 1
    assert all(medir(linha) <= 150 for linha in linhas)


def test_nenhuma_palavra_se_perde():
    texto = "a IA errou e você copiou sem conferir"
    linhas = quebrar_texto(texto, 120, medir)
    assert " ".join(linhas) == texto


def test_texto_vazio_devolve_lista_vazia():
    assert quebrar_texto("", 100, medir) == []


def test_palavra_maior_que_o_limite_fica_sozinha():
    assert quebrar_texto("supercalifragilistico oi", 50, medir) == ["supercalifragilistico", "oi"]


# ---------- montar_linhas_painel ----------

from src.texto import montar_linhas_painel


def test_painel_com_textos_curtos_mantem_o_layout_original():
    linhas, altura = montar_linhas_painel("Situação", ["a", "b", "c"], 500, medir)
    assert [y for _, y in linhas] == [110, 160, 200, 240]
    assert linhas[1][0] == "1 - a"
    assert altura == 220


def test_painel_quebra_situacao_e_opcoes_longas():
    longa = "texto muito longo " * 6
    linhas, altura = montar_linhas_painel(longa, [longa, "b", "c"], 300, medir)
    assert all(medir(texto) <= 300 for texto, _ in linhas)
    assert altura > 220


def test_painel_nao_perde_nenhuma_opcao():
    linhas, _ = montar_linhas_painel("s", ["um dois três", "quatro", "cinco"], 80, medir)
    textos = " ".join(t for t, _ in linhas)
    for numero in ("1 -", "2 -", "3 -"):
        assert numero in textos


def test_linhas_do_painel_ficam_em_ordem_crescente_de_y():
    linhas, _ = montar_linhas_painel("situação longa " * 5, ["opção longa " * 4] * 3, 200, medir)
    ys = [y for _, y in linhas]
    assert ys == sorted(ys) and len(set(ys)) == len(ys)