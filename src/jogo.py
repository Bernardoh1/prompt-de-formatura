"""Loop principal do jogo Prompt de Formatura."""
import math
import os
import random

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

# Pastas de recursos do jogo, a partir da pasta do projeto
PASTA_IMAGENS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "assets", "imagens"
)
PASTA_SONS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sons"
)

# Teclas 1, 2 e 3 -> número da opção (0, 1 ou 2)
TECLAS_OPCOES = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}

# Recompensa por livro coletado e quantidade de livros que surgem após cada escolha
PONTOS_POR_LIVRO = 10
GANHO_CONHECIMENTO_LIVRO = 1
LIVROS_INICIAIS = 3
LIVROS_POR_ESCOLHA = 2
DURACAO_DESTAQUE = 0.35


def desenhar_texto(tela, fonte, texto, x, y, cor=BRANCO):
    """Escreve um texto na tela, com o canto superior esquerdo em (x, y)."""
    tela.blit(fonte.render(texto, True, cor), (x, y))


def carregar_som_opcional(nome):
    """Carrega um arquivo de som de assets/sons se existir; retorna None caso contrário."""
    if not pygame.mixer.get_init():
        return None
    caminho = os.path.join(PASTA_SONS, nome)
    if os.path.exists(caminho):
        try:
            return pygame.mixer.Sound(caminho)
        except pygame.error:
            return None
    return None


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


def carregar_imagem_opcional(nome, altura):
    """Carrega uma imagem se ela existir em assets/imagens; caso contrário, retorna None."""
    caminho = os.path.join(PASTA_IMAGENS, nome)
    if os.path.exists(caminho):
        return carregar_imagem(nome, altura)
    return None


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


def criar_livro_fallback(tamanho=36):
    """Cria um sprite simples caso livro.png ainda não esteja na pasta."""
    superficie = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.rect(superficie, (34, 139, 34), (4, 6, tamanho - 8, tamanho - 12), border_radius=4)
    pygame.draw.rect(superficie, DOURADO, (tamanho // 2 - 4, tamanho // 2 - 4, 8, 8))
    return superficie


def gerar_livros(quantidade, imagem_livro, min_y, max_y, rects_evitar=None):
    """Gera novos livros coletáveis dentro da área caminhável da sala."""
    evitar = rects_evitar or []
    livros_novos = []
    largura_livro = imagem_livro.get_width()
    altura_livro = imagem_livro.get_height()
    min_x = 40
    max_x = max(min_x + 1, LARGURA_TELA - largura_livro - 40)
    max_y_seguro = max(min_y + 1, max_y - altura_livro)

    for _ in range(quantidade):
        rect_escolhido = None
        for _ in range(25):
            x = random.randint(min_x, max_x)
            y = random.randint(min_y, max_y_seguro)
            candidato = pygame.Rect(x, y, largura_livro, altura_livro)
            if not any(candidato.colliderect(r.inflate(24, 24)) for r in evitar):
                rect_escolhido = candidato
                break
        if rect_escolhido is None:
            rect_escolhido = pygame.Rect(
                random.randint(min_x, max_x),
                random.randint(min_y, max_y_seguro),
                largura_livro,
                altura_livro,
            )
        livros_novos.append({"rect": rect_escolhido, "coletado": False})
    return livros_novos


def executar_jogo():
    """Executa o loop principal do jogo e controla estado, escolhas e recorde."""
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)

    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 28)
    rodando = True

    som_livro = carregar_som_opcional("livro.wav")
    som_escolha = carregar_som_opcional("escolha.wav")
    som_fim = carregar_som_opcional("complete_level.wav")

    cenario = carregar_cenario(LARGURA_TELA, ALTURA_TELA)

    # Faixas semi-transparentes para manter o texto legível sobre o cenário
    barra_topo = pygame.Surface((LARGURA_TELA, 82), pygame.SRCALPHA)
    barra_topo.fill((0, 0, 0, 175))

    barra_rodape = pygame.Surface((LARGURA_TELA, 38), pygame.SRCALPHA)
    barra_rodape.fill((0, 0, 0, 175))

    # Imagens do jogo: a estudante (parada + animação), o robô da IA e o livro
    player_image = carregar_imagem("estudante.png", 100)
    gem_image = carregar_imagem("robo.png", 90)
    livro_image = carregar_imagem_opcional("livro.png", 38) or criar_livro_fallback(38)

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
    max_y_livros = ALTURA_TELA - 45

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
    livros = gerar_livros(
        LIVROS_INICIAIS,
        livro_image,
        min_y_cenario,
        max_y_livros,
        [jogador["rect"], gema["rect"]],
    )
    pontos_livros = 0
    livros_coletados = 0
    tempo_destaque = 0.0
    cor_destaque = DOURADO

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
    som_fim_tocado = False

    while rodando:
        dt = relogio.tick(FPS) / 1000.0
        if tempo_destaque > 0.0:
            tempo_destaque = max(0.0, tempo_destaque - dt)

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
                    if som_escolha is not None:
                        som_escolha.play()
                    tempo_destaque = DURACAO_DESTAQUE
                    cor_destaque = DOURADO
                    em_escolha = False
                    indice += 1
                    if indice < len(ESCOLHAS):
                        gema["rect"].x = int(LARGURA_TELA * ESCOLHAS[indice]["x_rel"])
                        livros.extend(
                            gerar_livros(
                                LIVROS_POR_ESCOLHA,
                                livro_image,
                                min_y_cenario,
                                max_y_livros,
                                [jogador["rect"], gema["rect"]],
                            )
                        )
                        mensagem = f"{mensagem}  |  +{LIVROS_POR_ESCOLHA} livros surgiram na sala!"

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
                    som_fim_tocado = False
                    pontos_livros = 0
                    livros_coletados = 0
                    tempo_destaque = 0.0
                    jogador["rect"].topleft = (100, chao_y)
                    direcao = "baixo"
                    movendo = False
                    indice_quadro = 0
                    gema["rect"].x = int(LARGURA_TELA * ESCOLHAS[0]["x_rel"])
                    livros = gerar_livros(
                        LIVROS_INICIAIS,
                        livro_image,
                        min_y_cenario,
                        max_y_livros,
                        [jogador["rect"], gema["rect"]],
                    )

        # Quando a última situação é resolvida, calcula a pontuação e salva o recorde
        if indice >= len(ESCOLHAS) and pontuacao is None:
            pontuacao = calcular_pontuacao(estado) + pontos_livros
            recorde = ler_recorde(CAMINHO_RECORDE)
            novo_recorde = pontuacao > recorde
            if novo_recorde:
                salvar_recorde(CAMINHO_RECORDE, pontuacao)
                recorde = pontuacao
            if som_fim is not None and not som_fim_tocado:
                som_fim.play()
                som_fim_tocado = True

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

        # Coleta de livros quando a estudante encosta neles
        if not em_escolha and not fim:
            for livro in livros:
                if not livro["coletado"] and verificar_colisao(jogador["rect"], livro["rect"]):
                    livro["coletado"] = True
                    livros_coletados += 1
                    estado["conhecimento"] = limitar_valor(
                        estado["conhecimento"] + GANHO_CONHECIMENTO_LIVRO, 0, 100
                    )
                    pontos_livros += PONTOS_POR_LIVRO
                    if som_livro is not None:
                        som_livro.play()
                    tempo_destaque = DURACAO_DESTAQUE
                    cor_destaque = (120, 255, 160)
                    mensagem = (
                        f"Livro coletado! +{GANHO_CONHECIMENTO_LIVRO} conhecimento e "
                        f"+{PONTOS_POR_LIVRO} pts"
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
            for livro in livros:
                if not livro["coletado"]:
                    tela.blit(livro_image, livro["rect"])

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

        if tempo_destaque > 0.0:
            raio = int(42 + (1.0 - tempo_destaque / DURACAO_DESTAQUE) * 18)
            pygame.draw.circle(tela, cor_destaque, jogador["rect"].center, raio, 3)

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
            f"Nota: {estado['nota']}   Conhecimento: {estado['conhecimento']}   Livros: {livros_coletados}   Recorde: {recorde}",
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
            pygame.draw.rect(tela, PRETO, (40, 90, LARGURA_TELA - 80, 295))
            desenhar_texto(tela, fonte, "Fim de jogo", 60, 108)
            desenhar_texto(tela, fonte, f"Dependência da IA: {estado['dependencia']}", 60, 142)
            desenhar_texto(
                tela, fonte,
                f"Livros coletados: {livros_coletados} (+{pontos_livros} pts extras)",
                60, 174,
            )
            desenhar_texto(tela, fonte, f"Pontuação: {pontuacao}   Recorde: {recorde}", 60, 206)
            desenhar_texto(tela, fonte, calcular_final(estado), 60, 238)
            if novo_recorde:
                desenhar_texto(tela, fonte, "Novo recorde!", 60, 270, DOURADO)
            desenhar_texto(tela, fonte, "R: jogar de novo   ESC: sair", 60, 335)

        pygame.display.flip()

    pygame.quit()