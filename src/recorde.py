"""Pontuação final e recorde do jogo Prompt de Formatura.

O recorde fica salvo em data/recorde.txt, como um número inteiro.
"""
import os

# Caminho do arquivo de recorde, a partir da pasta do projeto
CAMINHO_RECORDE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "data", "recorde.txt"
)


def calcular_pontuacao(estado):
    """Calcula a pontuação final de uma partida.

    O conhecimento vale mais que a nota, e a dependência da IA desconta pontos.
    A pontuação nunca fica abaixo de zero.

    Args:
        estado (dict): dicionário com "nota", "conhecimento" e "dependencia".

    Returns:
        int: pontuação final.
    """
    pontos = estado["nota"] + 5 * estado["conhecimento"] - 3 * estado["dependencia"]
    return max(0, pontos)


def ler_recorde(caminho=CAMINHO_RECORDE):
    """Lê o recorde salvo em arquivo.

    Args:
        caminho (str): caminho do arquivo de recorde.

    Returns:
        int: o recorde salvo, ou 0 se o arquivo não existir ou estiver inválido.
    """
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return int(arquivo.read().strip())
    except (OSError, ValueError):
        return 0


def salvar_recorde(caminho, pontos):
    """Grava o recorde em arquivo, criando a pasta se ela não existir.

    Args:
        caminho (str): caminho do arquivo de recorde.
        pontos (int): pontuação a ser salva como recorde.
    """
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(str(pontos))