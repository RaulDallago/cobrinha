import pygame
import random

pygame.init()

CELULA = 20
COLUNAS = 32
LINHAS = 24

# Cores
COR_FUNDO = (20, 24, 40)
COR_CORPO = (0, 170, 80)
COR_CABECA = (120, 255, 160)
COR_COMIDA = (230, 60, 60)
COR_TEXTO = (255, 255, 255)
COR_DESTAQUE = (255, 220, 0)
COR_PRETO = (0, 0, 0)
COR_BOTAO = (40, 120, 200)
COR_BOTAO_HOVER = (70, 160, 240)

tela = pygame.display.set_mode((COLUNAS * CELULA, LINHAS * CELULA))
pygame.display.set_caption("Cobrinha - Passo 11")
relogio = pygame.time.Clock()
fonte = pygame.font.Font(None, 36)
fonte_grande = pygame.font.Font(None, 80)

LARGURA = COLUNAS * CELULA
ALTURA = LINHAS * CELULA

# Botões (retângulos clicáveis)
BOTAO_JOGAR = pygame.Rect(LARGURA // 2 - 110, 300, 220, 50)
BOTAO_NOVO = pygame.Rect(LARGURA // 2 - 150, 250, 300, 50)
BOTAO_MENU = pygame.Rect(LARGURA // 2 - 150, 320, 300, 50)


def sortear_comida(cobra):
    while True:
        pos = (random.randint(0, COLUNAS - 1), random.randint(0, LINHAS - 1))
        if pos not in cobra:
            return pos


def reiniciar():
    cobra = [(16, 12)]
    comida = sortear_comida(cobra)
    return cobra, 1, 0, comida


def texto_central(texto, fonte_usada, cor, y):
    img = fonte_usada.render(texto, True, cor)
    tela.blit(img, (LARGURA // 2 - img.get_width() // 2, y))


def desenhar_botao(retangulo, texto, mouse):
    cor = COR_BOTAO_HOVER if retangulo.collidepoint(mouse) else COR_BOTAO
    pygame.draw.rect(tela, cor, retangulo, border_radius=10)
    pygame.draw.rect(tela, COR_TEXTO, retangulo, 2, border_radius=10)
    img = fonte.render(texto, True, COR_TEXTO)
    tela.blit(img, (retangulo.centerx - img.get_width() // 2,
                    retangulo.centery - img.get_height() // 2))


def desenhar_corpo(sx, sy):
    px = sx * CELULA
    py = sy * CELULA
    pygame.draw.rect(tela, COR_CORPO, (px + 1, py + 1, CELULA - 2, CELULA - 2))
    meio = py + CELULA // 2
    pygame.draw.line(tela, COR_PRETO, (px + 1, meio), (px + CELULA - 2, meio), 2)


def desenhar_cabeca(sx, sy, dx, dy):
    cx = sx * CELULA + CELULA // 2
    cy = sy * CELULA + CELULA // 2
    pygame.draw.circle(tela, COR_CABECA, (cx, cy), CELULA // 2 - 1)

    frente = 3
    lado = 4
    px, py = -dy, dx
    olho1 = (cx + dx * frente + px * lado, cy + dy * frente + py * lado)
    olho2 = (cx + dx * frente - px * lado, cy + dy * frente - py * lado)
    pygame.draw.circle(tela, COR_PRETO, olho1, 2)
    pygame.draw.circle(tela, COR_PRETO, olho2, 2)


cobra, dx, dy, comida = reiniciar()
estado = "menu"
recorde = 0

rodando = True
while rodando:
    mouse = pygame.mouse.get_pos()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        # Cliques do mouse nos botões
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if estado == "menu":
                if BOTAO_JOGAR.collidepoint(evento.pos):
                    cobra, dx, dy, comida = reiniciar()
                    estado = "jogando"
            elif estado == "game_over":
                if BOTAO_NOVO.collidepoint(evento.pos):
                    cobra, dx, dy, comida = reiniciar()
                    estado = "jogando"
                elif BOTAO_MENU.collidepoint(evento.pos):
                    estado = "menu"

        # Teclado
        if evento.type == pygame.KEYDOWN:
            if estado == "menu":
                if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    cobra, dx, dy, comida = reiniciar()
                    estado = "jogando"
            elif estado == "game_over":
                if evento.key == pygame.K_SPACE:
                    cobra, dx, dy, comida = reiniciar()
                    estado = "jogando"
                if evento.key == pygame.K_ESCAPE:
                    estado = "menu"
            else:
                if evento.key == pygame.K_LEFT and dx != 1:
                    dx, dy = -1, 0
                if evento.key == pygame.K_RIGHT and dx != -1:
                    dx, dy = 1, 0
                if evento.key == pygame.K_UP and dy != 1:
                    dx, dy = 0, -1
                if evento.key == pygame.K_DOWN and dy != -1:
                    dx, dy = 0, 1

    pontos = len(cobra) - 1

    # Lógica
    if estado == "jogando":
        cabeca_x, cabeca_y = cobra[0]
        nova_cabeca = (cabeca_x + dx, cabeca_y + dy)

        if (nova_cabeca[0] < 0 or nova_cabeca[0] >= COLUNAS or
                nova_cabeca[1] < 0 or nova_cabeca[1] >= LINHAS or
                nova_cabeca in cobra[:-1]):
            estado = "game_over"
            if pontos > recorde:
                recorde = pontos
        else:
            cobra.insert(0, nova_cabeca)
            if nova_cabeca == comida:
                comida = sortear_comida(cobra)
            else:
                cobra.pop()

    # Desenho
    tela.fill(COR_FUNDO)

    if estado == "menu":
        texto_central("COBRINHA", fonte_grande, COR_CABECA, 130)
        texto_central("Use as setas para mover", fonte, COR_DESTAQUE, 230)
        desenhar_botao(BOTAO_JOGAR, "JOGAR", mouse)
        if recorde > 0:
            texto_central("Recorde: " + str(recorde), fonte, COR_TEXTO, 400)
    else:
        centro = (comida[0] * CELULA + CELULA // 2, comida[1] * CELULA + CELULA // 2)
        pygame.draw.circle(tela, COR_COMIDA, centro, CELULA // 2 - 1)

        for sx, sy in cobra[1:]:
            desenhar_corpo(sx, sy)

        hx, hy = cobra[0]
        desenhar_cabeca(hx, hy, dx, dy)

        pontos = len(cobra) - 1
        img = fonte.render("Pontos: " + str(pontos), True, COR_TEXTO)
        tela.blit(img, (10, 10))
        img = fonte.render("Recorde: " + str(recorde), True, COR_TEXTO)
        tela.blit(img, (LARGURA - img.get_width() - 10, 10))

        if estado == "game_over":
            texto_central("GAME OVER", fonte_grande, COR_COMIDA, 150)
            desenhar_botao(BOTAO_NOVO, "JOGAR DE NOVO", mouse)
            desenhar_botao(BOTAO_MENU, "MENU", mouse)

    pygame.display.flip()

    velocidade = min(8 + pontos // 3, 18)
    relogio.tick(velocidade if estado == "jogando" else 30)

pygame.quit()
