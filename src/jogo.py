"""Loop principal do jogo Prompt de Formatura."""
import math
import os

import pygame

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    FPS,
    TITULO_JOGO,
    CINZA,
)

from src.funcoes import (
    limitar_valor,
    verificar_colisao,
    aplicar_escolha,
    calcular_final,
)
from src.eventos import ESCOLHAS
from src.recorde import (
    CAMINHO_RECORDE,
    calcular_pontuacao,
    ler_recorde,
    salvar_recorde,
)

BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
DOURADO = (255, 215, 0)

# Pasta com as imagens do jogo (assets/imagens), a partir da pasta do projeto
PASTA_IMAGENS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "assets", "imagens"
)

# Teclas 1, 2 e 3 -> número da opção (0, 1 ou 2)
TECLAS_OPCOES = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}


def desenhar_texto(tela, fonte, texto, x, y, cor=BRANCO):
    """Escreve um texto na tela, com o canto superior esquerdo em (x, y)."""
    tela.blit(fonte.render(texto, True, cor), (x, y))


def carregar_imagem(nome, altura):
    """Carrega um PNG de assets/imagens e ajusta para a altura pedida.

    Args:
        nome (str): nome do arquivo, por exemplo "estudante.png".
        altura (int): altura final em pixels (a largura mantém a proporção).

    Returns:
        pygame.Surface: imagem pronta para desenhar, com fundo transparente.
    """
    imagem = pygame.image.load(os.path.join(PASTA_IMAGENS, nome)).convert_alpha()
    largura = round(imagem.get_width() * altura / imagem.get_height())
    return pygame.transform.smoothscale(imagem, (largura, altura))


def executar_jogo():
    """Executa o loop principal do jogo e controla estado, escolhas e recorde."""
    pygame.init()

    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)

    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 28)
    rodando = True

    # Imagens do jogo: a estudante e o robô da IA (o robô é o ponto de escolha)
    player_image = carregar_imagem("estudante.png", 100)
    gem_image = carregar_imagem("robo.png", 90)

    # Os dois ficam "no chão" (mesmo y)
    chao_y = ALTURA_TELA - 200

    jogador = {
        "imagem": player_image,
        "imagem_esq": pygame.transform.flip(player_image, True, False),
        "rect": player_image.get_rect(topleft=(100, chao_y)),
    }
    gema = {
        "imagem": gem_image,
        "rect": gem_image.get_rect(topleft=(int(LARGURA_TELA * ESCOLHAS[0]["x_rel"]), chao_y)),
    }
    olhando_esquerda = False  # vira True quando a estudante anda para a esquerda

    velocidade = 5

    # Estado da partida: a dependência da IA fica escondida até o final
    estado = {"nota": 70, "conhecimento": 0, "dependencia": 0}
    indice = 0            # qual situação de escolha é a atual
    em_escolha = False    # True enquanto o painel de opções está aberto
    mensagem = ""         # resultado da última escolha

    # Pontuação final e recorde (calculados uma vez, quando a partida termina)
    pontuacao = None
    recorde = ler_recorde(CAMINHO_RECORDE)
    novo_recorde = False

    while rodando:
        relogio.tick(FPS)
        fim = indice >= len(ESCOLHAS)
        perto = verificar_colisao(jogador["rect"], gema["rect"])

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False

                elif em_escolha and evento.key in TECLAS_OPCOES:
                    escolha = ESCOLHAS[indice]
                    mensagem = aplicar_escolha(
                        estado, TECLAS_OPCOES[evento.key], escolha["ia_erra"]
                    )
                    em_escolha = False
                    indice += 1
                    if indice < len(ESCOLHAS):
                        gema["rect"].x = int(LARGURA_TELA * ESCOLHAS[indice]["x_rel"])

                elif evento.key == pygame.K_RETURN and perto and not fim:
                    em_escolha = True

                elif evento.key == pygame.K_r and fim:
                    # Jogar de novo: volta tudo ao começo (o recorde fica salvo)
                    estado = {"nota": 70, "conhecimento": 0, "dependencia": 0}
                    indice = 0
                    em_escolha = False
                    mensagem = ""
                    pontuacao = None
                    novo_recorde = False
                    jogador["rect"].topleft = (100, chao_y)
                    olhando_esquerda = False
                    gema["rect"].x = int(LARGURA_TELA * ESCOLHAS[0]["x_rel"])

        # Quando a última situação é resolvida, calcula a pontuação e salva o recorde
        if indice >= len(ESCOLHAS) and pontuacao is None:
            pontuacao = calcular_pontuacao(estado)
            recorde = ler_recorde(CAMINHO_RECORDE)
            novo_recorde = pontuacao > recorde
            if novo_recorde:
                salvar_recorde(CAMINHO_RECORDE, pontuacao)
                recorde = pontuacao

        # Atualiza o "fim" depois de tratar os eventos, para a tela já sair certa
        fim = indice >= len(ESCOLHAS)

        # Movimento nas 4 direções (apertando duas teclas, anda na diagonal),
        # e só quando o painel está fechado
        teclas = pygame.key.get_pressed()
        if not em_escolha and not fim:
            if teclas[pygame.K_LEFT]:
                jogador["rect"].x -= velocidade
                olhando_esquerda = True
            if teclas[pygame.K_RIGHT]:
                jogador["rect"].x += velocidade
                olhando_esquerda = False
            if teclas[pygame.K_UP]:
                jogador["rect"].y -= velocidade
            if teclas[pygame.K_DOWN]:
                jogador["rect"].y += velocidade

        # Mantém o jogador dentro da tela
        jogador["rect"].x = limitar_valor(
            jogador["rect"].x, 0, LARGURA_TELA - jogador["rect"].width
        )
        jogador["rect"].y = limitar_valor(
            jogador["rect"].y, 0, ALTURA_TELA - jogador["rect"].height
        )

        pygame.display.set_caption(
            f"{TITULO_JOGO} | Nota: {estado['nota']} | Conhecimento: {estado['conhecimento']}"
        )

        # ---------- Desenho ----------
        tela.fill(CINZA)

        if not fim:
            desenhar_texto(
                tela, fonte,
                f"Setas: andar   ENTER: decidir   ESC: sair   |   Situação {min(indice + 1, len(ESCOLHAS))} de {len(ESCOLHAS)}",
                20, ALTURA_TELA - 30, PRETO,
            )
            # O robô flutua devagar para cima e para baixo (só visual)
            flutuar = int(5 * math.sin(pygame.time.get_ticks() / 300))
            tela.blit(gema["imagem"], (gema["rect"].x, gema["rect"].y + flutuar))
            if perto and not em_escolha:
                desenhar_texto(
                    tela, fonte, "ENTER para decidir",
                    gema["rect"].x - 40, gema["rect"].y - 30, PRETO,
                )
        imagem_jogador = jogador["imagem_esq"] if olhando_esquerda else jogador["imagem"]
        tela.blit(imagem_jogador, jogador["rect"])

        desenhar_texto(
            tela, fonte,
            f"Nota: {estado['nota']}   Conhecimento: {estado['conhecimento']}   Recorde: {recorde}",
            20, 15, PRETO,
        )
        if mensagem and not em_escolha:
            desenhar_texto(tela, fonte, mensagem, 20, 50, PRETO)

        if em_escolha:
            escolha = ESCOLHAS[indice]
            pygame.draw.rect(tela, PRETO, (40, 90, LARGURA_TELA - 80, 220))
            desenhar_texto(tela, fonte, escolha["texto"], 60, 110)
            for i, opcao in enumerate(escolha["opcoes"]):
                desenhar_texto(tela, fonte, f"{i + 1} - {opcao}", 60, 160 + i * 40)

        if fim:
            pygame.draw.rect(tela, PRETO, (40, 90, LARGURA_TELA - 80, 260))
            desenhar_texto(tela, fonte, "Fim de jogo", 60, 110)
            desenhar_texto(tela, fonte, f"Dependência da IA: {estado['dependencia']}", 60, 150)
            desenhar_texto(tela, fonte, f"Pontuação: {pontuacao}   Recorde: {recorde}", 60, 185)
            desenhar_texto(tela, fonte, calcular_final(estado), 60, 220)
            if novo_recorde:
                desenhar_texto(tela, fonte, "Novo recorde!", 60, 255, DOURADO)
            desenhar_texto(tela, fonte, "R: jogar de novo   ESC: sair", 60, 300)

        pygame.display.flip()

    pygame.quit()