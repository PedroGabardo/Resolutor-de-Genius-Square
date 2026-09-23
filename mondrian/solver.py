"""
solver.py
Resolvedor automático do tabuleiro Genius Square / Mondrian (8x8).
"""

import random

# ---------- Configuração do tabuleiro (8x8) ----------
LINHAS = 8
COLUNAS = 8
LETRAS_LINHA = "ABCDEFGH"

# ---------- Peças (conforme pecas_tabela.txt) ----------
PECAS = {
    "vermelho1": [(0, 0), (0, 1), (1, 0), (1, 1)],
    "vermelho2": [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "branco1":   [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)],
    "branco2":   [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3)],
    "amarelo1":  [(0, 0), (0, 1), (0, 2), (0, 3)],
    "amarelo2":  [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
    "azul1":     [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4)],
    "azul2":     [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2), (2, 3)],
}


def sortear_dados():
    """Sorteia posições de obstáculos aleatórias no tabuleiro 8x8."""
    celulas = set()
    while len(celulas) < 6:
        l = random.choice(LETRAS_LINHA)
        c = random.randint(1, COLUNAS)
        celulas.add(f"{l}{c}")
    return list(celulas)


def codigo_para_celula(codigo):
    """Converte em coordenada lógica (linha, coluna), 0-based."""
    letra = codigo[0].upper()
    numero = int(codigo[1:]) - 1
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
        atual = [(c, -l) for (l, c) in atual]
        variacoes.add(_normalizar(atual))
        espelho = [(l, -c) for (l, c) in atual]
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
    print("Bloqueios sorteados:", resultados)
    solucao = resolver_tabuleiro(resultados)

    if solucao is None:
        print("Nenhuma solução encontrada.")
    else:
        print("\nSolução encontrada:\n")
        imprimir_tabuleiro(resultados, solucao)