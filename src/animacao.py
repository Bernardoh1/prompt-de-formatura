"""Escolha do quadro de animação da estudante (lógica pura, sem Pygame)."""

# Quantos quadros existem em cada pasta de direção (assets/imagens/estudante/).
# O "lado" é desenhado virado para a esquerda; a direita é o espelho dele.
QUADROS_ESTUDANTE = {"baixo": 3, "cima": 2, "lado": 4}

# Ordem dos quadros enquanto a estudante anda, em cada direção.
CICLO_ANDANDO = {
    "baixo": [0, 1, 0, 2],
    "cima": [0, 1],
    "esquerda": [1, 2, 3, 2],
    "direita": [1, 2, 3, 2],
}


def escolher_indice(direcao, andando, tempo_ms, intervalo_ms=130):
    """Escolhe qual quadro da animação mostrar.

    Args:
        direcao (str): "baixo", "cima", "esquerda" ou "direita".
        andando (bool): True se uma seta está apertada.
        tempo_ms (int): tempo do jogo em milissegundos (pygame.time.get_ticks()).
        intervalo_ms (int): quanto tempo cada quadro fica na tela.

    Returns:
        int: posição do quadro na lista da direção. Parada, devolve sempre 0.
    """
    if not andando:
        return 0
    ciclo = CICLO_ANDANDO[direcao]
    return ciclo[(tempo_ms // intervalo_ms) % len(ciclo)]