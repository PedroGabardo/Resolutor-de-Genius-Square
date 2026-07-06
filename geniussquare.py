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
pygame.display.set_caption("Genius Square")
clock = pygame.time.Clock()

# ---------- Cores ----------
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
CINZA_ESCURO = (40, 40, 40)
VERDE_TABULEIRO = (25, 60, 35)
LINHA_TABULEIRO = (70, 120, 80)

# ---------- Tabuleiro 6x6 ----------
TABULEIRO_COLUNAS = 6
TABULEIRO_LINHAS = 6
TABULEIRO_X = LARGURA - (TABULEIRO_COLUNAS * TAMANHO_BLOCO) - 60
TABULEIRO_Y = 60
TABULEIRO_X -= TABULEIRO_X % TAMANHO_BLOCO
TABULEIRO_Y -= TABULEIRO_Y % TAMANHO_BLOCO
TABULEIRO_LARGURA_PX = TABULEIRO_COLUNAS * TAMANHO_BLOCO
TABULEIRO_ALTURA_PX = TABULEIRO_LINHAS * TAMANHO_BLOCO

# ---------- Nova Estrutura de Botões (Grade 2x2 sem colisões) ----------
BOTAO_LARGURA, BOTAO_ALTURA = 120, 40
BOTAO_Y_BASE = TABULEIRO_Y + TABULEIRO_ALTURA_PX + 20

# Centraliza as duas colunas de botões alinhadas horizontalmente abaixo do tabuleiro
X_COL1 = TABULEIRO_X + (TABULEIRO_LARGURA_PX - (2 * BOTAO_LARGURA + 10)) // 2
X_COL2 = X_COL1 + BOTAO_LARGURA + 10

BOTAO_SORTEAR = pygame.Rect(X_COL1, BOTAO_Y_BASE, BOTAO_LARGURA, BOTAO_ALTURA)
BOTAO_REINICIAR = pygame.Rect(X_COL2, BOTAO_Y_BASE, BOTAO_LARGURA, BOTAO_ALTURA)
BOTAO_RESOLVER = pygame.Rect(X_COL1, BOTAO_Y_BASE + BOTAO_ALTURA + 10, BOTAO_LARGURA, BOTAO_ALTURA)
BOTAO_TODOS = pygame.Rect(X_COL2, BOTAO_Y_BASE + BOTAO_ALTURA + 10, BOTAO_LARGURA, BOTAO_ALTURA)

# ---------- Dados do Genius Square ----------
dado1 = ['F1', 'F1', 'F1', 'A6', 'A6', 'A6']
dado2 = ['C6', 'A4', 'B5', 'C5', 'F6', 'D6']
dado3 = ['C2', 'B1', 'B3', 'A2', 'B2', 'A3']
dado4 = ['C1', 'B1', 'D2', 'A1', 'F3', 'E2']
dado5 = ['D4', 'C4', 'E3', 'B4', 'C3', 'D3']
dado6 = ['F2', 'A5', 'F2', 'A5', 'E1', 'B6']
dado7 = ['F5', 'E5', 'F4', 'D5', 'E6', 'E4']
DADOS = [dado1, dado2, dado3, dado4, dado5, dado6, dado7]

LETRAS_LINHA = "ABCDEF"  # A=linha0, B=linha1, ...


def celula_para_pixels(codigo):
    #Converte código tipo 'A3' em pixels (x, y) no tabuleiro
    letra = codigo[0].upper()
    numero = int(codigo[1]) - 1  # coluna: 1-based → 0-based
    linha = LETRAS_LINHA.index(letra)   # linha: 0-based
    x = TABULEIRO_X + numero * TAMANHO_BLOCO
    y = TABULEIRO_Y + linha * TAMANHO_BLOCO
    return x, y


def sortear_dados():
    #Sorteia um resultado por dado e retorna lista de 7 códigos de célula.
    todos = [random.choice(dado) for dado in DADOS]
    repete = len(todos) != len(set(todos))
    while repete:
        todos = [random.choice(dado) for dado in DADOS]
        repete = len(todos) != len(set(todos))
    return todos


def alinhar_a_grade(valor):
    return round(valor / TAMANHO_BLOCO) * TAMANHO_BLOCO


# ---------- Definição das peças ----------
PECAS = {
    "marrom":  {"cor": (139, 90, 43),  "blocos": [(0, 0), (0, 1)]},
    "azul":    {"cor": (20, 90, 200),  "blocos": [(0, 0)]},
    "laranja": {"cor": (255, 140, 0),  "blocos": [(0, 0), (0, 1), (0, 2)]},
    "roxo":    {"cor": (140, 0, 140),  "blocos": [(0, 0), (1, 0), (1, 1)]},
    "vermelho":{"cor": (230, 0, 0),    "blocos": [(0, 0), (0, 1), (1, 1), (1, 2)]},
    "verde":   {"cor": (0, 140, 60),   "blocos": [(0, 0), (0, 1), (1, 0), (1, 1)]},
    "cinza":   {"cor": (130, 130, 130),"blocos": [(0, 0), (0, 1), (0, 2), (0, 3)]},
    "ciano":   {"cor": (0, 175, 230),  "blocos": [(0, 0), (1, 0), (1, 1), (1, 2)]},
    "amarelo": {"cor": (255, 220, 0),  "blocos": [(0, 0), (0, 1), (0, 2), (1, 1)]},
}

NOMES_ORDENADOS = ["marrom", "azul", "laranja", "roxo", "vermelho",
                   "verde", "cinza", "ciano", "amarelo"]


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


# ---------- Cria as peças principais (sem cilindros ainda) ----------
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


def criar_cilindros(resultados_dados):
    #Cria 7 cilindros já posicionados nas células sorteadas pelos dados.
    #resultados_dados: lista de 7 strings tipo ['A3', 'F1', ...]
    
    cor_cilindro = PECAS["azul"]["cor"]
    cilindros = []
    for i, codigo in enumerate(resultados_dados):
        px, py = celula_para_pixels(codigo)
        cilindro = Peca(
            f"cilindro_{i+1}",
            cor_cilindro,
            [(0, 0)],
            px,
            py,
            forma="circulo"
        )
        cilindros.append(cilindro)
    return cilindros


def criar_tudo(resultados_dados=None):
    #"Recria peças principais + cilindros posicionados pelos dados.
    if resultados_dados is None:
        resultados_dados = sortear_dados()
    pecas_principais, x_ultima, y_ultima = criar_pecas_principais()
    cilindros = criar_cilindros(resultados_dados)
    return pecas_principais + cilindros, resultados_dados


# ---------- Contagem de soluções (em thread separada) ----------
LIMITE_CONTAGEM = 15000

_lock_contagem = threading.Lock()
_id_calculo_atual = 0          # identifica qual é a requisição de cálculo mais recente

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


# ---------- Estado inicial: sorteia dados e posiciona cilindros ----------
resultados_dados = sortear_dados()
pecas, resultados_dados = criar_tudo(resultados_dados)
indice_selecionado = 0
iniciar_calculo_solucoes(resultados_dados)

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

    letras = "ABCDEF"
    for l in range(TABULEIRO_LINHAS):
        letra = fonte_legenda.render(letras[l], True, BRANCO)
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
        txt = fonte_dado.render(f"Dado {i+1}: {res}", True, (200, 200, 200))
        surface.blit(txt, (x0, y0 + i * 22))
    return y0 + len(resultados) * 22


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
                    pecas, resultados_dados = criar_tudo(resultados_dados)
                    indice_selecionado = 0
                    arrastando = False
                    continue

                if BOTAO_SORTEAR.collidepoint(pos):
                    resultados_dados = sortear_dados()
                    pecas, resultados_dados = criar_tudo(resultados_dados)
                    indice_selecionado = 0
                    arrastando = False
                    iniciar_calculo_solucoes(resultados_dados)
                    continue

                if BOTAO_RESOLVER.collidepoint(pos):
                    resolver_e_posicionar()
                    arrastando = False
                    continue

                if BOTAO_TODOS.collidepoint(pos):
                    iniciar_calculo_solucoes(resultados_dados)  # CORRIGIDO: Adicionado chamada correta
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
                    # NOVA REGRA: Se a peça for um cilindro, impede que ela seja largada fora do tabuleiro
                    if peca_sel.nome.startswith("cilindro_"):
                        peca_sel.x = nova_x
                        peca_sel.y = nova_y
                        if not peca_dentro_do_tabuleiro(peca_sel):
                            peca_sel.x, peca_sel.y = pos_antes_arrastar
                            continue

                    peca_sel.x = nova_x
                    peca_sel.y = nova_y

                    # NOVA LOGICA: Se o usuário moveu um cilindro, recalcula as coordenadas dinamicamente
                    if peca_sel.nome.startswith("cilindro_"):
                        novos_dados = []
                        for p in pecas:
                            if p.nome.startswith("cilindro_"):
                                c = int((p.x - TABULEIRO_X) // TAMANHO_BLOCO) + 1
                                l = int((p.y - TABULEIRO_Y) // TAMANHO_BLOCO)
                                if 0 <= l < TABULEIRO_LINHAS and 1 <= c <= TABULEIRO_COLUNAS:
                                    novos_dados.append(f"{LETRAS_LINHA[l]}{c}")
                        
                        # Atualiza a lista de dados e reinicia a busca por soluções com a nova configuração do tabuleiro
                        if len(novos_dados) == 7:
                            resultados_dados = novos_dados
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
        tela, BOTAO_SORTEAR, "Sortear Dados",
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