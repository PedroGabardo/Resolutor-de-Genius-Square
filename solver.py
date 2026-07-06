"""
solver.py
Resolvedor automático do tabuleiro Genius Square.

Este módulo é independente do pygame: trabalha apenas com coordenadas
lógicas (linha, coluna) de 0 a 5, exatamente como os `blocos` das peças
em genius_square.py. Pode ser importado pelo jogo (para um botão
"Resolver") ou executado sozinho para testes (`python solver.py`).
"""

import random

# ---------- Configuração do tabuleiro ----------
LINHAS = 6
COLUNAS = 6
LETRAS_LINHA = "ABCDEF"

# ---------- Peças (mesmas formas de genius_square.py) ----------
PECAS = {
    "marrom":   [(0, 0), (0, 1)],
    "azul":     [(0, 0)],
    "laranja":  [(0, 0), (0, 1), (0, 2)],
    "roxo":     [(0, 0), (1, 0), (1, 1)],
    "vermelho": [(0, 0), (0, 1), (1, 1), (1, 2)],
    "verde":    [(0, 0), (0, 1), (1, 0), (1, 1)],
    "cinza":    [(0, 0), (0, 1), (0, 2), (0, 3)],
    "ciano":    [(0, 0), (1, 0), (1, 1), (1, 2)],
    "amarelo":  [(0, 0), (0, 1), (0, 2), (1, 1)],
}

# ---------- Dados (mesmos de genius_square.py, para testes standalone) ----------
DADOS = [
    ['F1', 'F1', 'F1', 'A6', 'A6', 'A6'],
    ['C6', 'A4', 'B5', 'C5', 'F6', 'D6'],
    ['C2', 'B1', 'B3', 'A2', 'B2', 'A3'],
    ['C1', 'B1', 'D2', 'A1', 'F3', 'E2'],
    ['D4', 'C4', 'E3', 'B4', 'C3', 'D3'],
    ['F2', 'A5', 'F2', 'A5', 'E1', 'B6'],
    ['F5', 'E5', 'F4', 'D5', 'E6', 'E4'],
]


def sortear_dados():
    """Sorteia um resultado por dado e retorna lista de 7 códigos de célula."""
    todos = [random.choice(dado) for dado in DADOS]
    repete = len(todos) != len(set(todos))
    while repete:
        todos = [random.choice(dado) for dado in DADOS]
    return todos


def codigo_para_celula(codigo):
    """Converte em coordenada lógica (linha, coluna), 0-based."""
    letra = codigo[0].upper()
    numero = int(codigo[1]) - 1
    linha = LETRAS_LINHA.index(letra)
    return (linha, numero)


# ---------- Geração de variações (rotações + espelhamentos) ----------
def _normalizar(blocos):
    min_l = min(b[0] for b in blocos)
    min_c = min(b[1] for b in blocos)
    return tuple(sorted((l - min_l, c - min_c) for l, c in blocos))


def gerar_variacoes(blocos):
    """Gera todas as orientações únicas de uma peça (até 8: 4 rotações x espelho)."""
    variacoes = set()
    atual = list(blocos)
    for _ in range(4):
        atual = [(c, -l) for (l, c) in atual]      # rotaciona 90°
        variacoes.add(_normalizar(atual))
        espelho = [(l, -c) for (l, c) in atual]     # espelha horizontalmente
        variacoes.add(_normalizar(espelho))
    return list(variacoes)


def gerar_todas_variacoes():
    """Pré-computa as variações de todas as peças, uma única vez."""
    return {nome: gerar_variacoes(blocos) for nome, blocos in PECAS.items()}


# ---------- Backtracking ----------
def _cabe(posicoes, ocupado):
    for (l, c) in posicoes:
        if l < 0 or l >= LINHAS or c < 0 or c >= COLUNAS:
            return False
        if (l, c) in ocupado:
            return False
    return True


def _proxima_celula_vazia(ocupado):
    for l in range(LINHAS):
        for c in range(COLUNAS):
            if (l, c) not in ocupado:
                return (l, c)
    return None


def _resolver(ocupado, pecas_restantes, variacoes_por_peca):
    celula = _proxima_celula_vazia(ocupado)

    if celula is None:
        return [] if not pecas_restantes else None

    if not pecas_restantes:
        return None

    l0, c0 = celula
    for nome in pecas_restantes:
        for variacao in variacoes_por_peca[nome]:
            for (dl, dc) in variacao:
                offset_l = l0 - dl
                offset_c = c0 - dc
                posicoes = [(l + offset_l, c + offset_c) for (l, c) in variacao]

                if _cabe(posicoes, ocupado):
                    novo_ocupado = ocupado | set(posicoes)
                    resto = pecas_restantes - {nome}
                    resultado = _resolver(novo_ocupado, resto, variacoes_por_peca)
                    if resultado is not None:
                        return [(nome, posicoes)] + resultado
    return None


def _resolver_todas(ocupado, pecas_restantes, variacoes_por_peca, caminho):
    """Generator: produz (yield) cada solução completa encontrada, uma por vez."""
    celula = _proxima_celula_vazia(ocupado)

    if celula is None:
        if not pecas_restantes:
            yield list(caminho)
        return

    if not pecas_restantes:
        return

    l0, c0 = celula
    for nome in pecas_restantes:
        for variacao in variacoes_por_peca[nome]:
            for (dl, dc) in variacao:
                offset_l = l0 - dl
                offset_c = c0 - dc
                posicoes = [(l + offset_l, c + offset_c) for (l, c) in variacao]

                if _cabe(posicoes, ocupado):
                    novo_ocupado = ocupado | set(posicoes)
                    resto = pecas_restantes - {nome}
                    caminho.append((nome, posicoes))
                    yield from _resolver_todas(novo_ocupado, resto, variacoes_por_peca, caminho)
                    caminho.pop()


def contar_solucoes(resultados_dados=None, limite=None, bloqueadas=None, pecas_restantes=None):
    """
    Conta quantas soluções distintas existem para o estado atual do tabuleiro.
    Suporta passagem direta de blocos bloqueados e peças restantes modificadas pelo usuário.
    """
    if bloqueadas is None:
        bloqueadas = {codigo_para_celula(c) for c in resultados_dados} if resultados_dados else set()
    if pecas_restantes is None:
        pecas_restantes = frozenset(PECAS.keys())

    variacoes = gerar_todas_variacoes()

    contador = 0
    for _ in _resolver_todas(bloqueadas, pecas_restantes, variacoes, []):
        contador += 1
        if limite is not None and contador >= limite:
            break
    return contador


def resolver_tabuleiro(resultados_dados):
    """
    Recebe a lista de 7 códigos sorteados e retorna a primeira solução válida.
    """
    bloqueadas = {codigo_para_celula(c) for c in resultados_dados}
    variacoes = gerar_todas_variacoes()
    pecas_restantes = frozenset(PECAS.keys())
    return _resolver(bloqueadas, pecas_restantes, variacoes)


def imprimir_tabuleiro(resultados_dados, solucao):
    grid = [["." for _ in range(COLUNAS)] for _ in range(LINHAS)]

    for codigo in resultados_dados:
        l, c = codigo_para_celula(codigo)
        grid[l][c] = "#"

    if solucao:
        for nome, posicoes in solucao:
            inicial = nome[0].upper()
            for (l, c) in posicoes:
                grid[l][c] = inicial

    print("   " + " ".join(str(i + 1) for i in range(COLUNAS)))
    for i, linha in enumerate(grid):
        print(f"{LETRAS_LINHA[i]}  " + " ".join(linha))


if __name__ == "__main__":
    resultados = sortear_dados()
    print("Dados sorteados:", resultados)
    solucao = resolver_tabuleiro(resultados)

    if solucao is None:
        print("Nenhuma solução encontrada.")
    else:
        print("\nSolução encontrada:\n")
        imprimir_tabuleiro(resultados, solucao)