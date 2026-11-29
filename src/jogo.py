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

from src.animacao import QUADROS_ESTUDANTE, escolher_indice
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
from src.texto import montar_linhas_painel, quebrar_texto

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

# Tamanho da estudante: o mesmo multiplicador para todos os quadros (mantém a proporção)
ESCALA_ESTUDANTE = 1.15

# Faixas seguras para manter o HUD legível e os itens na área de circulação
ALTURA_BARRA_TOPO = 100
ALTURA_BARRA_RODAPE = 38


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


def carregar_imagem(nome, altura=None, escala=1.0):
    """Carrega uma imagem de assets/imagens e ajusta o tamanho.

    Args:
        nome (str): caminho dentro de assets/imagens, por exemplo "robo.png".
        altura (int): altura final em pixels (a largura mantém a proporção).
        escala (float): multiplicador do tamanho original, usado se altura não for dada.

    Returns:
        pygame.Surface: imagem pronta para desenhar, com transparência quando houver.
    """
    caminho = os.path.join(PASTA_IMAGENS, nome)
    superficie = pygame.image.load(caminho)
    if nome.lower().endswith(".png") or superficie.get_alpha() is not None:
        imagem = superficie.convert_alpha()
    else:
        imagem = superficie.convert()
    if altura is not None:
        escala = altura / imagem.get_height()
    tamanho = (round(imagem.get_width() * escala), round(imagem.get_height() * escala))
    return pygame.transform.smoothscale(imagem, tamanho)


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


def achar_imagem(nome):
    """Procura uma imagem em assets/imagens e em assets/imagens/estudante.

    Returns:
        str | None: caminho relativo a assets/imagens, ou None se não existir.
    """
    for pasta in ("", "estudante"):
        relativo = os.path.join(pasta, nome)
        if os.path.exists(os.path.join(PASTA_IMAGENS, relativo)):
            return relativo
    return None


def criar_estudante_fallback(altura=100):
    """Cria um boneco simples caso as imagens da estudante não estejam na pasta."""
    superficie = pygame.Surface((altura * 3 // 5, altura), pygame.SRCALPHA)
    centro = superficie.get_width() // 2
    pygame.draw.circle(superficie, (230, 190, 150), (centro, altura // 5), altura // 5)
    pygame.draw.rect(superficie, (34, 139, 34), (centro - 16, altura * 2 // 5, 32, altura * 3 // 5))
    return superficie


def carregar_estudante(fallback, escala=ESCALA_ESTUDANTE):
    """Carrega os quadros da estudante, organizados por direção.

    Os arquivos (baixo_0.png, cima_0.png, lado_0.png...) podem estar em
    assets/imagens ou em assets/imagens/estudante. Os quadros de lado estão
    virados para a esquerda; os da direita são o espelho deles.

    Args:
        fallback (pygame.Surface): imagem usada se faltar algum arquivo.
        escala (float): multiplicador de tamanho, igual para todos os quadros.

    Returns:
        dict: {"baixo": [...], "cima": [...], "esquerda": [...], "direita": [...]}
    """
    quadros = {}
    for direcao, quantidade in QUADROS_ESTUDANTE.items():
        lista = []
        for i in range(quantidade):
            relativo = achar_imagem(f"{direcao}_{i}.png")
            if relativo is not None:
                lista.append(carregar_imagem(relativo, escala=escala))
        quadros[direcao] = lista if lista else [fallback]
    quadros["esquerda"] = quadros.pop("lado")
    quadros["direita"] = [
        pygame.transform.flip(quadro, True, False) for quadro in quadros["esquerda"]
    ]
    return quadros


def criar_livro_fallback(tamanho=36):
    """Cria um sprite simples caso livro.png ainda não esteja na pasta."""
    superficie = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.rect(superficie, (34, 139, 34), (4, 6, tamanho - 8, tamanho - 12), border_radius=4)
    pygame.draw.rect(superficie, DOURADO, (tamanho // 2 - 4, tamanho // 2 - 4, 8, 8))
    return superficie


def posicionar_robo(robo_rect, escolha, chao_y, min_y, max_y):
    """Posiciona o robô com margem lateral e dentro da área caminhável da sala."""
    margem_x = 90
    x_ideal = int(LARGURA_TELA * escolha.get("x_rel", 0.5))
    x_seguro = limitar_valor(
        x_ideal, margem_x, max(margem_x + 1, LARGURA_TELA - robo_rect.width - margem_x)
    )

    y_rel = escolha.get("y_rel")
    if y_rel is not None:
        y_ideal = int(ALTURA_TELA * y_rel)
    else:
        y_ideal = chao_y
    y_seguro = limitar_valor(
        y_ideal, min_y, max(min_y + 1, max_y - robo_rect.height)
    )
    robo_rect.topleft = (x_seguro, y_seguro)


def gerar_livros(quantidade, imagem_livro, min_y, max_y, rects_evitar=None):
    """Gera novos livros coletáveis dentro da área caminhável, sem sobrepor outros itens."""
    evitar = list(rects_evitar or [])
    livros_novos = []
    largura_livro = imagem_livro.get_width()
    altura_livro = imagem_livro.get_height()
    min_x = 70
    max_x = max(min_x + 1, LARGURA_TELA - largura_livro - 70)
    min_y_seguro = max(min_y, ALTURA_BARRA_TOPO + 24)
    max_y_seguro = max(min_y_seguro + 1, max_y - altura_livro - 12)

    for _ in range(quantidade):
        rect_escolhido = None
        for _ in range(35):
            x = random.randint(min_x, max_x)
            y = random.randint(min_y_seguro, max_y_seguro)
            candidato = pygame.Rect(x, y, largura_livro, altura_livro)
            if not any(candidato.colliderect(r.inflate(36, 36)) for r in evitar):
                rect_escolhido = candidato
                break
        if rect_escolhido is None:
            rect_escolhido = pygame.Rect(
                random.randint(min_x, max_x),
                random.randint(min_y_seguro, max_y_seguro),
                largura_livro,
                altura_livro,
            )
        livros_novos.append({"rect": rect_escolhido, "coletado": False})
        evitar.append(rect_escolhido)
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
    barra_topo = pygame.Surface((LARGURA_TELA, ALTURA_BARRA_TOPO), pygame.SRCALPHA)
    barra_topo.fill((0, 0, 0, 175))

    barra_rodape = pygame.Surface((LARGURA_TELA, ALTURA_BARRA_RODAPE), pygame.SRCALPHA)
    barra_rodape.fill((0, 0, 0, 175))

    # Imagens do jogo: a estudante (quadros por direção), o robô da IA e o livro
    estudante_fallback = (
        carregar_imagem_opcional("estudante.png", 100) or criar_estudante_fallback(100)
    )
    quadros = carregar_estudante(estudante_fallback)
    gem_image = carregar_imagem("robo.png", 90)
    livro_image = carregar_imagem_opcional("livro.png", 38) or criar_livro_fallback(38)

    # Posição no chão da sala de aula e limites da área caminhável
    chao_y = ALTURA_TELA - 165
    min_y_cenario = max(ALTURA_BARRA_TOPO + 20, int(ALTURA_TELA * 0.45))
    max_y_area = ALTURA_TELA - ALTURA_BARRA_RODAPE - 10

    jogador = {"rect": quadros["baixo"][0].get_rect(topleft=(110, chao_y))}
    gema = {
        "imagem": gem_image,
        "rect": gem_image.get_rect(),
    }
    posicionar_robo(gema["rect"], ESCOLHAS[0], chao_y, min_y_cenario, max_y_area)

    livros = gerar_livros(
        LIVROS_INICIAIS,
        livro_image,
        min_y_cenario,
        max_y_area,
        [jogador["rect"], gema["rect"]],
    )
    pontos_livros = 0
    livros_coletados = 0
    tempo_destaque = 0.0
    cor_destaque = DOURADO

    direcao = "baixo"       # "baixo", "cima", "esquerda" ou "direita"
    movendo = False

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
                        posicionar_robo(
                            gema["rect"], ESCOLHAS[indice], chao_y, min_y_cenario, max_y_area
                        )
                        rects_ativos = [jogador["rect"], gema["rect"]] + [
                            l["rect"] for l in livros if not l["coletado"]
                        ]
                        livros.extend(
                            gerar_livros(
                                LIVROS_POR_ESCOLHA,
                                livro_image,
                                min_y_cenario,
                                max_y_area,
                                rects_ativos,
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
                    jogador["rect"].topleft = (110, chao_y)
                    direcao = "baixo"
                    movendo = False
                    posicionar_robo(
                        gema["rect"], ESCOLHAS[0], chao_y, min_y_cenario, max_y_area
                    )
                    livros = gerar_livros(
                        LIVROS_INICIAIS,
                        livro_image,
                        min_y_cenario,
                        max_y_area,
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
            jogador["rect"].y, min_y_cenario, max_y_area - jogador["rect"].height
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

            tela.blit(barra_rodape, (0, ALTURA_TELA - ALTURA_BARRA_RODAPE))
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

        # Quadro da estudante: parada usa o primeiro, andando percorre o ciclo.
        # Os quadros têm tamanhos um pouco diferentes, então ficam alinhados pelos pés.
        n_quadro = escolher_indice(direcao, movendo, pygame.time.get_ticks())
        lista_quadros = quadros[direcao]
        quadro = lista_quadros[n_quadro % len(lista_quadros)]
        tela.blit(quadro, (
            jogador["rect"].centerx - quadro.get_width() // 2,
            jogador["rect"].bottom - quadro.get_height(),
        ))

        desenhar_texto(
            tela, fonte,
            f"Nota: {estado['nota']}   Conhecimento: {estado['conhecimento']}   Livros: {livros_coletados}   Recorde: {recorde}",
            20, 15, BRANCO,
        )
        if mensagem and not em_escolha:
            # Mensagem longa vai para a linha de baixo, em vez de sair da tela
            linhas = quebrar_texto(mensagem, LARGURA_TELA - 40, lambda t: fonte.size(t)[0])
            for n, linha in enumerate(linhas[:2]):
                desenhar_texto(tela, fonte, linha, 20, 48 + n * 24, BRANCO)

        if em_escolha:
            escolha = ESCOLHAS[indice]
            # Textos longos quebram em mais linhas, e o painel cresce para caber
            linhas_painel, altura_painel = montar_linhas_painel(
                escolha["texto"], escolha["opcoes"],
                LARGURA_TELA - 120, lambda t: fonte.size(t)[0],
            )
            pygame.draw.rect(tela, PRETO, (40, 90, LARGURA_TELA - 80, altura_painel))
            for texto_linha, y_linha in linhas_painel:
                desenhar_texto(tela, fonte, texto_linha, 60, y_linha)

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