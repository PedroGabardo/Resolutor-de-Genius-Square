import pygame
import sys
import random
import threading

from solver import resolver_tabuleiro, contar_solucoes

pygame.init()

# ---------- Configurações ----------
LARGURA, ALTURA = 1300, 680
TAMANHO_BLOCO = 35
FPS = 60

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Genius Square / Mondrian (8x8)")
clock = pygame.time.Clock()

# ---------- Cores ----------
PRETO = (0, 0, 0)
BRANCO = (220, 220, 220)
CINZA_ESCURO = (40, 40, 40)
VERDE_TABULEIRO = (25, 60, 35)
LINHA_TABULEIRO = (70, 120, 80)

# ---------- Tabuleiro 8x8 ----------
TABULEIRO_COLUNAS = 8
TABULEIRO_LINHAS = 8
LETRAS_LINHA = "ABCDEFGH"

TABULEIRO_X = LARGURA - (TABULEIRO_COLUNAS * TAMANHO_BLOCO) - 60
TABULEIRO_Y = 60
TABULEIRO_X -= TABULEIRO_X % TAMANHO_BLOCO
TABULEIRO_Y -= TABULEIRO_Y % TAMANHO_BLOCO
TABULEIRO_LARGURA_PX = TABULEIRO_COLUNAS * TAMANHO_BLOCO
TABULEIRO_ALTURA_PX = TABULEIRO_LINHAS * TAMANHO_BLOCO

# ---------- Estrutura de Botões ----------
BOTAO_LARGURA, BOTAO_ALTURA = 130, 40
BOTAO_Y_BASE = TABULEIRO_Y + TABULEIRO_ALTURA_PX + 20

X_COL1 = TABULEIRO_X + (TABULEIRO_LARGURA_PX - (2 * BOTAO_LARGURA + 10)) // 2
X_COL2 = X_COL1 + BOTAO_LARGURA + 10

BOTAO_SORTEAR = pygame.Rect(X_COL1, BOTAO_Y_BASE, BOTAO_LARGURA, BOTAO_ALTURA)
BOTAO_REINICIAR = pygame.Rect(X_COL2, BOTAO_Y_BASE, BOTAO_LARGURA, BOTAO_ALTURA)
BOTAO_RESOLVER = pygame.Rect(X_COL1, BOTAO_Y_BASE + BOTAO_ALTURA + 10, BOTAO_LARGURA, BOTAO_ALTURA)
BOTAO_TODOS = pygame.Rect(X_COL2, BOTAO_Y_BASE + BOTAO_ALTURA + 10, BOTAO_LARGURA, BOTAO_ALTURA)

# ---------- Obstáculos ----------
FORMAS_OBSTACULOS = [
    ("obstaculo_1x1", [(0, 0)]),
    ("obstaculo_2x1", [(0, 0), (0, 1)]),
    ("obstaculo_3x1", [(0, 0), (0, 1), (0, 2)]),
]


def celula_para_pixels(codigo):
    letra = codigo[0].upper()
    numero = int(codigo[1:]) - 1
    linha = LETRAS_LINHA.index(letra)
    x = TABULEIRO_X + numero * TAMANHO_BLOCO
    y = TABULEIRO_Y + linha * TAMANHO_BLOCO
    return x, y


def celula_para_codigo(linha, coluna):
    return f"{LETRAS_LINHA[linha]}{coluna + 1}"


def alinhar_a_grade(valor):
    return round(valor / TAMANHO_BLOCO) * TAMANHO_BLOCO


# ---------- Definição das peças (conforme pecas_tabela.txt) ----------
PECAS = {
    "vermelho1": {"cor": (240, 0, 0),     "blocos": [(0, 0), (0, 1), (1, 0), (1, 1)]},
    "vermelho2": {"cor": (220, 0, 0),     "blocos": [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)]},
    "branco1":   {"cor": (255, 255, 255), "blocos": [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]},
    "branco2":   {"cor": (240, 240, 240), "blocos": [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3)]},
    "amarelo1":  {"cor": (255, 220, 0),   "blocos": [(0, 0), (0, 1), (0, 2), (0, 3)]},
    "amarelo2":  {"cor": (235, 200, 0),   "blocos": [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]},
    "azul1":     {"cor": (0, 0, 240),     "blocos": [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4)]},
    "azul2":     {"cor": (0, 0, 220),     "blocos": [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2), (2, 3)]},
}

NOMES_ORDENADOS = [
    "vermelho1", "vermelho2", "branco1", "branco2",
    "amarelo1", "amarelo2", "azul1", "azul2"
]


class Peca:
    def __init__(self, nome, cor, blocos, x, y, forma="quadrado"):
        self.nome = nome
        self.cor = cor
        self.blocos = blocos[:]
        self.x = x
        self.y = y
        self.forma = forma

    def desenhar(self, surface, selecionada=False):
        for (linha, coluna) in self.blocos:
            rect = pygame.Rect(
                self.x + coluna * TAMANHO_BLOCO,
                self.y + linha * TAMANHO_BLOCO,
                TAMANHO_BLOCO,
                TAMANHO_BLOCO
            )
            borda_cor = (255, 255, 0) if selecionada else BRANCO
            espessura = 3 if selecionada else 2

            if self.forma == "circulo":
                centro = rect.center
                raio = TAMANHO_BLOCO // 2
                pygame.draw.circle(surface, self.cor, centro, raio)
                pygame.draw.circle(surface, borda_cor, centro, raio, espessura)
            else:
                pygame.draw.rect(surface, self.cor, rect)
                pygame.draw.rect(surface, borda_cor, rect, espessura)

    def mover(self, dx, dy):
        self.x += dx * TAMANHO_BLOCO
        self.y += dy * TAMANHO_BLOCO

    def rotacionar(self):
        novos_blocos = [(c, -l) for (l, c) in self.blocos]
        min_l = min(b[0] for b in novos_blocos)
        min_c = min(b[1] for b in novos_blocos)
        self.blocos = [(l - min_l, c - min_c) for (l, c) in novos_blocos]

    def espelhar(self):
        novos_blocos = [(l, -c) for (l, c) in self.blocos]
        min_c = min(b[1] for b in novos_blocos)
        self.blocos = [(l, c - min_c) for (l, c) in novos_blocos]


def criar_pecas_principais():
    pecas = []
    x_inicial, y_inicial = alinhar_a_grade(50), alinhar_a_grade(50)
    passo_x = alinhar_a_grade(220)
    passo_y = alinhar_a_grade(180)
    x, y = x_inicial, y_inicial
    coluna_max = 3
    contador = 0

    for nome in NOMES_ORDENADOS:
        dados = PECAS[nome]
        peca = Peca(nome, dados["cor"], dados["blocos"], x, y)
        pecas.append(peca)
        x += passo_x
        contador += 1
        if contador % coluna_max == 0:
            x = x_inicial
            y += passo_y

    return pecas, x, y


def criar_obstaculos():
    obstaculos = []
    for nome, blocos in FORMAS_OBSTACULOS:
        obstaculos.append(Peca(nome, PRETO, blocos, 0, 0, forma="quadrado"))
    return obstaculos


def _variacoes_obstaculo(blocos):
    horizontal = tuple(sorted(blocos))
    vertical = tuple(sorted((c, l) for (l, c) in blocos))
    variacoes = [horizontal]
    if vertical not in variacoes:
        variacoes.append(vertical)
    return variacoes


def posicionar_obstaculos_aleatoriamente(obstaculos):
    ocupado = set()

    for peca in obstaculos:
        variacoes = _variacoes_obstaculo(peca.blocos)
        candidatos = []
        for linha0 in range(TABULEIRO_LINHAS):
            for coluna0 in range(TABULEIRO_COLUNAS):
                for variacao in variacoes:
                    celulas = [(linha0 + l, coluna0 + c) for (l, c) in variacao]
                    if any(l >= TABULEIRO_LINHAS or c >= TABULEIRO_COLUNAS for l, c in celulas):
                        continue
                    if any((l, c) in ocupado for l, c in celulas):
                        continue
                    candidatos.append((linha0, coluna0, variacao, celulas))

        linha0, coluna0, variacao, celulas = random.choice(candidatos)
        peca.blocos = list(variacao)
        peca.x = TABULEIRO_X + coluna0 * TAMANHO_BLOCO
        peca.y = TABULEIRO_Y + linha0 * TAMANHO_BLOCO
        ocupado.update(celulas)

    return obstaculos


# Número máximo de sorteios aleatórios que serão tentados até encontrar um
# tabuleiro com exatamente uma solução, antes de desistir e aceitar o que
# tiver de melhor (evita travar o app caso a sorte esteja muito ruim).
MAX_TENTATIVAS_SOLUCAO_UNICA = 3000


def gerar_obstaculos_com_solucao_unica(max_tentativas=MAX_TENTATIVAS_SOLUCAO_UNICA):
    """
    Sorteia posições de obstáculos repetidamente até obter um tabuleiro que
    tenha exatamente 1 solução (nem 0, nem mais de 1).

    Usa contar_solucoes(..., limite=2): a busca é interrompida assim que uma
    segunda solução é encontrada, então descartar tabuleiros ruins é rápido.
    """
    melhor_obstaculos = None
    melhor_resultados = None

    for _ in range(max_tentativas):
        obstaculos = criar_obstaculos()
        posicionar_obstaculos_aleatoriamente(obstaculos)
        resultados_dados = obter_codigos_bloqueados(obstaculos)

        qtd = contar_solucoes(resultados_dados=resultados_dados, limite=2)

        if qtd == 1:
            return obstaculos, resultados_dados

        # Guarda o último tentado como fallback, só para o caso extremo de
        # esgotarmos as tentativas sem achar solução única.
        melhor_obstaculos, melhor_resultados = obstaculos, resultados_dados

    print(
        f"Aviso: não foi possível gerar um tabuleiro com solução única em "
        f"{max_tentativas} tentativas. Usando o último tabuleiro sorteado."
    )
    return melhor_obstaculos, melhor_resultados


def obter_codigos_bloqueados(obstaculos):
    codigos = []
    for peca in obstaculos:
        coluna0 = int(round((peca.x - TABULEIRO_X) / TAMANHO_BLOCO))
        linha0 = int(round((peca.y - TABULEIRO_Y) / TAMANHO_BLOCO))
        for (l, c) in peca.blocos:
            codigos.append(celula_para_codigo(linha0 + l, coluna0 + c))
    return codigos


def criar_tudo(manter_obstaculos=None):
    pecas_principais, x_ultima, y_ultima = criar_pecas_principais()

    if manter_obstaculos is not None:
        obstaculos = manter_obstaculos
        resultados_dados = obter_codigos_bloqueados(obstaculos)
    else:
        obstaculos, resultados_dados = gerar_obstaculos_com_solucao_unica()

    return pecas_principais + obstaculos, resultados_dados


# ---------- Contagem de soluções ----------
LIMITE_CONTAGEM = 15000

_lock_contagem = threading.Lock()
_id_calculo_atual = 0

qtd_solucoes = None
texto_qtd_solucoes = "Calculando..."


def _worker_contagem(resultados, meu_id):
    total = contar_solucoes(resultados, limite=LIMITE_CONTAGEM)
    texto = f"{total}+" if total >= LIMITE_CONTAGEM else str(total)

    global qtd_solucoes, texto_qtd_solucoes
    with _lock_contagem:
        if meu_id == _id_calculo_atual:
            qtd_solucoes = total
            texto_qtd_solucoes = texto


def iniciar_calculo_solucoes(resultados):
    global _id_calculo_atual, texto_qtd_solucoes
    with _lock_contagem:
        _id_calculo_atual += 1
        meu_id = _id_calculo_atual
        texto_qtd_solucoes = "Calculando..."

    thread = threading.Thread(
        target=_worker_contagem,
        args=(resultados, meu_id),
        daemon=True,
    )
    thread.start()


def definir_contagem_conhecida(qtd):
    """
    Define diretamente o texto/contador de soluções quando o valor já é
    conhecido (por exemplo, logo após gerar_obstaculos_com_solucao_unica),
    evitando recalcular à toa em uma thread.
    """
    global _id_calculo_atual, qtd_solucoes, texto_qtd_solucoes
    with _lock_contagem:
        _id_calculo_atual += 1
        qtd_solucoes = qtd
        texto_qtd_solucoes = str(qtd)


# ---------- Estado inicial ----------

pecas, resultados_dados = criar_tudo()
indice_selecionado = 0
# criar_tudo() já garante solução única quando sorteia obstáculos novos.
definir_contagem_conhecida(1)

# ---------- Fontes ----------
fonte = pygame.font.SysFont("Arial", 20)
fonte_vitoria = pygame.font.SysFont("Arial", 60, bold=True)
fonte_legenda = pygame.font.SysFont("Arial", 18, bold=True)
fonte_botao = pygame.font.SysFont("Arial", 18, bold=True)
fonte_dado = pygame.font.SysFont("Arial", 16)


def desenhar_grid(surface):
    cor_grid = (30, 30, 30)
    for x in range(0, LARGURA, TAMANHO_BLOCO):
        pygame.draw.line(surface, cor_grid, (x, 0), (x, ALTURA))
    for y in range(0, ALTURA, TAMANHO_BLOCO):
        pygame.draw.line(surface, cor_grid, (0, y), (LARGURA, y))


def desenhar_tabuleiro(surface):
    fundo = pygame.Rect(TABULEIRO_X, TABULEIRO_Y, TABULEIRO_LARGURA_PX, TABULEIRO_ALTURA_PX)
    pygame.draw.rect(surface, VERDE_TABULEIRO, fundo)

    for c in range(TABULEIRO_COLUNAS + 1):
        x = TABULEIRO_X + c * TAMANHO_BLOCO
        pygame.draw.line(surface, LINHA_TABULEIRO, (x, TABULEIRO_Y), (x, TABULEIRO_Y + TABULEIRO_ALTURA_PX))
    for l in range(TABULEIRO_LINHAS + 1):
        y = TABULEIRO_Y + l * TAMANHO_BLOCO
        pygame.draw.line(surface, LINHA_TABULEIRO, (TABULEIRO_X, y), (TABULEIRO_X + TABULEIRO_LARGURA_PX, y))

    pygame.draw.rect(surface, BRANCO, fundo, 3)

    for c in range(TABULEIRO_COLUNAS):
        numero = fonte_legenda.render(str(c + 1), True, BRANCO)
        centro_x = TABULEIRO_X + c * TAMANHO_BLOCO + TAMANHO_BLOCO // 2
        rect_numero = numero.get_rect(center=(centro_x, TABULEIRO_Y - 12))
        surface.blit(numero, rect_numero)

    for l in range(TABULEIRO_LINHAS):
        letra = fonte_legenda.render(LETRAS_LINHA[l], True, BRANCO)
        centro_y = TABULEIRO_Y + l * TAMANHO_BLOCO + TAMANHO_BLOCO // 2
        rect_letra = letra.get_rect(center=(TABULEIRO_X - 14, centro_y))
        surface.blit(letra, rect_letra)


def desenhar_botao(surface, rect, texto, hover=False, cor_base=(60, 20, 20), cor_hover=(90, 30, 30)):
    pos_mouse = pygame.mouse.get_pos()
    sobre = rect.collidepoint(pos_mouse)
    cor_fundo = cor_hover if sobre else cor_base
    pygame.draw.rect(surface, cor_fundo, rect, border_radius=6)
    pygame.draw.rect(surface, BRANCO, rect, 2, border_radius=6)
    txt = fonte_botao.render(texto, True, BRANCO)
    rect_txt = txt.get_rect(center=rect.center)
    surface.blit(txt, rect_txt)


def desenhar_resultados_dados(surface, resultados):
    x0 = TABULEIRO_X
    y0 = BOTAO_RESOLVER.bottom + 18
    for i, res in enumerate(resultados):
        txt = fonte_dado.render(f"Bloqueio {i+1}: {res}", True, (200, 200, 200))
        surface.blit(txt, (x0, y0 + i * 20))
    return y0 + len(resultados) * 20


def desenhar_contagem_solucoes(surface, y0, texto_qtd):
    if texto_qtd == "Calculando...":
        cor = (140, 140, 220)
    elif texto_qtd == "0":
        cor = (230, 60, 60)
    else:
        cor = (255, 215, 0)
    txt = fonte_dado.render(f"Soluções possíveis: {texto_qtd}", True, cor)
    surface.blit(txt, (TABULEIRO_X, y0 + 10))


def ponto_dentro_da_peca(peca, pos_mouse):
    mx, my = pos_mouse
    for (linha, coluna) in peca.blocos:
        rect = pygame.Rect(
            peca.x + coluna * TAMANHO_BLOCO,
            peca.y + linha * TAMANHO_BLOCO,
            TAMANHO_BLOCO,
            TAMANHO_BLOCO
        )
        if peca.forma == "circulo":
            centro = rect.center
            raio = TAMANHO_BLOCO // 2
            dist = ((mx - centro[0]) ** 2 + (my - centro[1]) ** 2) ** 0.5
            if dist <= raio:
                return True
        else:
            if rect.collidepoint(mx, my):
                return True
    return False


def obter_celulas_peca(peca, x=None, y=None):
    if x is None:
        x = peca.x
    if y is None:
        y = peca.y
    x = alinhar_a_grade(x)
    y = alinhar_a_grade(y)
    celulas = set()
    for (linha, coluna) in peca.blocos:
        celulas.add((x + coluna * TAMANHO_BLOCO, y + linha * TAMANHO_BLOCO))
    return celulas


def colide_com_outras(peca, x, y, indice_atual):
    celulas_peca = obter_celulas_peca(peca, x, y)
    for i, outra in enumerate(pecas):
        if i == indice_atual:
            continue
        celulas_outra = obter_celulas_peca(outra)
        if celulas_peca & celulas_outra:
            return True
    return False


def peca_dentro_do_tabuleiro(peca):
    for (x_cel, y_cel) in obter_celulas_peca(peca):
        if x_cel < TABULEIRO_X or y_cel < TABULEIRO_Y:
            return False
        if x_cel + TAMANHO_BLOCO > TABULEIRO_X + TABULEIRO_LARGURA_PX:
            return False
        if y_cel + TAMANHO_BLOCO > TABULEIRO_Y + TABULEIRO_ALTURA_PX:
            return False
    return True


def encontrar_peca_no_topo(pos_mouse):
    for i in range(len(pecas) - 1, -1, -1):
        if ponto_dentro_da_peca(pecas[i], pos_mouse):
            return i
    return None


def aplicar_solucao(solucao):
    posicoes_por_nome = {nome: posicoes for nome, posicoes in solucao}

    for peca in pecas:
        if peca.nome not in posicoes_por_nome:
            continue

        posicoes = posicoes_por_nome[peca.nome]
        min_l = min(l for l, c in posicoes)
        min_c = min(c for l, c in posicoes)

        peca.blocos = [(l - min_l, c - min_c) for l, c in posicoes]
        peca.x = TABULEIRO_X + min_c * TAMANHO_BLOCO
        peca.y = TABULEIRO_Y + min_l * TAMANHO_BLOCO


def resolver_e_posicionar():
    solucao = resolver_tabuleiro(resultados_dados)
    if solucao is not None:
        aplicar_solucao(solucao)
    return solucao


def verificar_vitoria():
    if not arrastando:
        return all(peca_dentro_do_tabuleiro(peca) for peca in pecas)


# ---------- Loop principal ----------
arrastando = False
offset_x, offset_y = 0, 0
pos_antes_arrastar = (0, 0)

rodando = True
while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_TAB:
                indice_selecionado = (indice_selecionado + 1) % len(pecas)

            elif evento.key == pygame.K_r:
                pecas[indice_selecionado].rotacionar()

            elif evento.key == pygame.K_f:
                pecas[indice_selecionado].espelhar()

        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                pos = pygame.mouse.get_pos()

                if BOTAO_REINICIAR.collidepoint(pos):
                    obstaculos_atuais = [p for p in pecas if p.nome.startswith("obstaculo_")]
                    pecas, resultados_dados = criar_tudo(manter_obstaculos=obstaculos_atuais)
                    indice_selecionado = 0
                    arrastando = False
                    continue

                if BOTAO_SORTEAR.collidepoint(pos):
                    pecas, resultados_dados = criar_tudo()
                    indice_selecionado = 0
                    arrastando = False
                    # criar_tudo() já garante solução única quando sorteia
                    # obstáculos novos (manter_obstaculos=None).
                    definir_contagem_conhecida(1)
                    continue

                if BOTAO_RESOLVER.collidepoint(pos):
                    resolver_e_posicionar()
                    arrastando = False
                    continue

                if BOTAO_TODOS.collidepoint(pos):
                    iniciar_calculo_solucoes(resultados_dados)
                    continue

                i = encontrar_peca_no_topo(pos)
                if i is not None:
                    peca = pecas.pop(i)
                    pecas.append(peca)
                    indice_selecionado = len(pecas) - 1

                    arrastando = True
                    offset_x = pos[0] - peca.x
                    offset_y = pos[1] - peca.y
                    pos_antes_arrastar = (peca.x, peca.y)

        elif evento.type == pygame.MOUSEBUTTONUP:
            if evento.button == 1:
                arrastando = False
                peca_sel = pecas[indice_selecionado]
                nova_x = alinhar_a_grade(peca_sel.x)
                nova_y = alinhar_a_grade(peca_sel.y)

                if colide_com_outras(peca_sel, nova_x, nova_y, indice_selecionado):
                    peca_sel.x, peca_sel.y = pos_antes_arrastar
                else:
                    if peca_sel.nome.startswith("obstaculo_"):
                        peca_sel.x = nova_x
                        peca_sel.y = nova_y
                        if not peca_dentro_do_tabuleiro(peca_sel):
                            peca_sel.x, peca_sel.y = pos_antes_arrastar
                            continue

                    peca_sel.x = nova_x
                    peca_sel.y = nova_y

                    if peca_sel.nome.startswith("obstaculo_"):
                        obstaculos_atuais = [p for p in pecas if p.nome.startswith("obstaculo_")]
                        todos_dentro = all(peca_dentro_do_tabuleiro(p) for p in obstaculos_atuais)

                        if todos_dentro:
                            resultados_dados = obter_codigos_bloqueados(obstaculos_atuais)
                            iniciar_calculo_solucoes(resultados_dados)

        elif evento.type == pygame.MOUSEMOTION:
            if arrastando:
                mx, my = evento.pos
                pecas[indice_selecionado].x = mx - offset_x
                pecas[indice_selecionado].y = my - offset_y

    # ---------- Desenho ----------
    tela.fill(PRETO)
    desenhar_grid(tela)
    desenhar_tabuleiro(tela)

    desenhar_botao(
        tela, BOTAO_SORTEAR, "Sortear Posições",
        cor_base=(20, 60, 100), cor_hover=(40, 90, 150)
    )

    desenhar_botao(tela, BOTAO_REINICIAR, "Reiniciar")

    desenhar_botao(
        tela, BOTAO_RESOLVER, "Resolver",
        cor_base=(20, 90, 40), cor_hover=(30, 130, 60)
    )

    desenhar_botao(
        tela, BOTAO_TODOS, "Todas soluções",
        cor_base=(50, 235, 190), cor_hover=(70, 255, 210)
    )

    y_apos_dados = desenhar_resultados_dados(tela, resultados_dados)
    desenhar_contagem_solucoes(tela, y_apos_dados, texto_qtd_solucoes)

    for i, peca in enumerate(pecas):
        peca.desenhar(tela, selecionada=(i == indice_selecionado))

    nome_atual = pecas[indice_selecionado].nome
    texto_sel = fonte.render(f"Peça selecionada: {nome_atual}", True, (255, 255, 0))
    tela.blit(texto_sel, (20, ALTURA - 130))

    # ---------- Verificação de vitória ----------
    if verificar_vitoria():
        texto_vitoria = fonte_vitoria.render("VOCÊ VENCEU!", True, (255, 255, 0))
        fundo_vitoria = texto_vitoria.get_rect(center=(LARGURA // 2, 60))
        fundo_rect = fundo_vitoria.inflate(40, 20)
        pygame.draw.rect(tela, (0, 0, 0), fundo_rect)
        pygame.draw.rect(tela, (255, 255, 0), fundo_rect, 3)
        tela.blit(texto_vitoria, fundo_vitoria)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()