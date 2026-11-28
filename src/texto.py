"""Quebra de texto em linhas (lógica pura, sem Pygame)."""


def quebrar_texto(texto, largura_max, medir):
    """Divide um texto em linhas que cabem em uma largura máxima.

    Args:
        texto (str): texto a ser dividido.
        largura_max (int): largura máxima de cada linha, em pixels.
        medir (callable): função que recebe um texto e devolve sua largura em pixels
            (no jogo, usa-se ``lambda t: fonte.size(t)[0]``).

    Returns:
        list[str]: linhas do texto. Uma palavra maior que a largura fica sozinha na linha.
    """
    linhas = []
    atual = ""
    for palavra in texto.split():
        tentativa = palavra if not atual else atual + " " + palavra
        if atual and medir(tentativa) > largura_max:
            linhas.append(atual)
            atual = palavra
        else:
            atual = tentativa
    if atual:
        linhas.append(atual)
    return linhas