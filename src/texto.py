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


def montar_linhas_painel(situacao, opcoes, largura_max, medir,
                         y_inicial=110, altura_linha=26, espaco_opcoes=14, y_painel=90):
    """Monta as linhas do painel de escolha, quebrando textos que não cabem.

    Args:
        situacao (str): texto da situação.
        opcoes (list[str]): as opções, que serão numeradas "1 - ...", "2 - ...".
        largura_max (int): largura máxima de cada linha, em pixels.
        medir (callable): função que devolve a largura de um texto em pixels.
        y_inicial (int): posição vertical da primeira linha.
        altura_linha (int): distância entre linhas do mesmo texto.
        espaco_opcoes (int): espaço extra entre uma opção e a seguinte.
        y_painel (int): posição vertical do topo do painel.

    Returns:
        tuple: (linhas, altura_painel), em que linhas é uma lista de (texto, y).
    """
    linhas = []
    y = y_inicial
    for parte in quebrar_texto(situacao, largura_max, medir):
        linhas.append((parte, y))
        y += altura_linha
    # A primeira opção fica 50 pixels abaixo da última linha da situação
    y = (linhas[-1][1] if linhas else y_inicial - 50) + 50
    for i, opcao in enumerate(opcoes):
        for parte in quebrar_texto(f"{i + 1} - {opcao}", largura_max, medir):
            linhas.append((parte, y))
            y += altura_linha
        y += espaco_opcoes
    altura_painel = max(220, y - y_painel + 20)
    return linhas, altura_painel