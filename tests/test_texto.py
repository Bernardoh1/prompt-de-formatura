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