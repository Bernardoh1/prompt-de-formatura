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
    """Carrega uma imagem de assets/imagens e ajusta para a altura pedida.

    Args:
        nome (str): nome do arquivo, por exemplo "estudante.png".
        altura (int): altura final em pixels (a largura mantém a proporção).

    Returns:
        pygame.Surface: imagem pronta para desenhar, com transparência quando houver.
    """
    caminho = os.path.join(PASTA_IMAGENS, nome)
    superficie = pygame.image.load(caminho)
    if nome.lower().endswith(".png") or superficie.get_alpha() is not None:
        imagem = superficie.convert_alpha()
    else:
        imagem = superficie.convert()
    largura = round(imagem.get_width() * altura / imagem.get_height())
    return pygame.transform.smoothscale(imagem, (largura, altura))


def carregar_cenario(largura, altura):
    """Carrega o cenário da sala de aula em assets/imagens, com fallback."""
    for nome in ("cenario.png", "cenario.jpg"):
        caminho = os.path.join(PASTA_IMAGENS, nome)
        if os.path.exists(caminho):
            superficie = pygame.image.load(caminho)
            if nome.lower().endswith(".png") or superficie.get_alpha() is not None:
                superficie = superficie.convert_alpha()
            else:
                superficie = superficie.convert()
            return pygame.transform.smoothscale(superficie, (largura, altura))
    return None


def carregar_quadros(nomes, altura, fallback):
    """Carrega uma lista de quadros de animação; usa fallback se faltar algum."""
    quadros = []
    for nome in nomes:
        caminho = os.path.join(PASTA_IMAGENS, nome)
        if os.path.exists(caminho):
            quadros.append(carregar_imagem(nome, altura))
    return quadros if quadros else [fallback]


def executar_jogo():
    """Executa o loop principal do jogo e controla estado, escolhas e recorde."""
    pygame.init()

    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)

    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 28)
    rodando = True

    cenario = carregar_cenario(LARGURA_TELA, ALTURA_TELA)

    # Faixas semi-transparentes para manter o texto legível sobre o cenário
    barra_topo = pygame.Surface((LARGURA_TELA, 82), pygame.SRCALPHA)
    barra_topo.fill((0, 0, 0, 175))

    barra_rodape = pygame.Surface((LARGURA_TELA, 38), pygame.SRCALPHA)
    barra_rodape.fill((0, 0, 0, 175))

    # Imagens do jogo: a estudante (parada + animação) e o robô da IA
    player_image = carregar_imagem("estudante.png", 100)
    gem_image = carregar_imagem("robo.png", 90)

    quadros_baixo = carregar_quadros(
        ["baixo_0.png", "baixo_1.png", "baixo_2.png"], 100, player_image
    )
    quadros_cima = carregar_quadros(
        ["cima_0.png", "cima_1.png"], 100, player_image
    )
    quadros_lado_dir = carregar_quadros(
        ["lado_0.png", "lado_1.png", "lado_2.png", "lado_3.png"], 100, player_image
    )
    quadros_lado_esq = [
        pygame.transform.flip(quadro, True, False) for quadro in quadros_lado_dir
    ]

    # Posição no chão da sala de aula e limite superior da área caminhável
    chao_y = ALTURA_TELA - 165
    min_y_cenario = int(ALTURA_TELA * 0.45)

    jogador = {
        "imagem": player_image,
        "imagem_esq": pygame.transform.flip(player_image, True, False),
        "rect": player_image.get_rect(topleft=(100, chao_y)),
    }
    gema = {
        "imagem": gem_image,
        "rect": gem_image.get_rect(
            topleft=(int(LARGURA_TELA * ESCOLHAS[0]["x_rel"]), chao_y)
        ),
    }

    direcao = "baixo"       # "baixo", "cima", "esquerda" ou "direita"
    movendo = False
    tempo_anim = 0.0
    indice_quadro = 0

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
        dt = relogio.tick(FPS) / 1000.0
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
                    direcao = "baixo"
                    movendo = False
                    indice_quadro = 0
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
        dx = 0
        dy = 0
        if not em_escolha and not fim:
            if teclas[pygame.K_LEFT]:
                dx -= velocidade
            if teclas[pygame.K_RIGHT]:
                dx += velocidade
            if teclas[pygame.K_UP]:
                dy -= velocidade
            if teclas[pygame.K_DOWN]:
                dy += velocidade

        movendo = (dx != 0 or dy != 0)
        if dx < 0:
            direcao = "esquerda"
        elif dx > 0:
            direcao = "direita"
        elif dy < 0:
            direcao = "cima"
        elif dy > 0:
            direcao = "baixo"

        jogador["rect"].x += dx
        jogador["rect"].y += dy

        # Mantém o jogador dentro da área caminhável da sala
        jogador["rect"].x = limitar_valor(
            jogador["rect"].x, 0, LARGURA_TELA - jogador["rect"].width
        )
        jogador["rect"].y = limitar_valor(
            jogador["rect"].y, min_y_cenario, ALTURA_TELA - jogador["rect"].height
        )

        # Atualiza o quadro de animação quando está andando
        if movendo:
            tempo_anim += dt
            if tempo_anim >= 0.14:
                tempo_anim = 0.0
                indice_quadro += 1
        else:
            tempo_anim = 0.0
            indice_quadro = 0

        pygame.display.set_caption(
            f"{TITULO_JOGO} | Nota: {estado['nota']} | Conhecimento: {estado['conhecimento']}"
        )

        # ---------- Desenho ----------
        if cenario is not None:
            tela.blit(cenario, (0, 0))
        else:
            tela.fill(CINZA)

        tela.blit(barra_topo, (0, 0))

        if not fim:
            tela.blit(barra_rodape, (0, ALTURA_TELA - 38))
            desenhar_texto(
                tela, fonte,
                f"Setas: andar   ENTER: decidir   ESC: sair   |   Situação {min(indice + 1, len(ESCOLHAS))} de {len(ESCOLHAS)}",
                20, ALTURA_TELA - 30, BRANCO,
            )
            # O robô flutua devagar para cima e para baixo (só visual)
            flutuar = int(5 * math.sin(pygame.time.get_ticks() / 300))
            tela.blit(gema["imagem"], (gema["rect"].x, gema["rect"].y + flutuar))
            if perto and not em_escolha:
                desenhar_texto(
                    tela, fonte, "ENTER para decidir",
                    gema["rect"].x - 40, gema["rect"].y - 30, BRANCO,
                )

        if direcao == "cima":
            lista_quadros = quadros_cima
        elif direcao == "direita":
            lista_quadros = quadros_lado_dir
        elif direcao == "esquerda":
            lista_quadros = quadros_lado_esq
        else:
            lista_quadros = quadros_baixo

        if movendo:
            imagem_jogador = lista_quadros[indice_quadro % len(lista_quadros)]
        else:
            imagem_jogador = lista_quadros[0]

        tela.blit(imagem_jogador, jogador["rect"])

        desenhar_texto(
            tela, fonte,
            f"Nota: {estado['nota']}   Conhecimento: {estado['conhecimento']}   Recorde: {recorde}",
            20, 15, BRANCO,
        )
        if mensagem and not em_escolha:
            desenhar_texto(tela, fonte, mensagem, 20, 48, BRANCO)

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