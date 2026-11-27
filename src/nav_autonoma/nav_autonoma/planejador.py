import heapq

DIRECOES = {
    'up': (-1, 0),
    'right': (0, 1),
    'down': (1, 0),
    'left': (0, -1),
}

PASSAVEIS = ('f', 'r', 't')


def vizinho(pos, direcao):
    dl, dc = DIRECOES[direcao]
    return (pos[0] + dl, pos[1] + dc)


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_estrela(mapa, inicio, alvo):
    fila = [(manhattan(inicio, alvo), 0, inicio)]
    custo = {inicio: 0}
    veio_de = {inicio: None}

    while fila:
        _, g, atual = heapq.heappop(fila)
        if atual == alvo:
            break
        if g > custo[atual]:
            continue  
        for direcao in DIRECOES:
            prox = vizinho(atual, direcao)
            if mapa.get(prox) not in PASSAVEIS:
                continue
            if prox not in custo or g + 1 < custo[prox]:
                custo[prox] = g + 1
                veio_de[prox] = atual
                heapq.heappush(fila, (g + 1 + manhattan(prox, alvo), g + 1, prox))

    if alvo not in veio_de:
        return []
    caminho = [alvo]
    while veio_de[caminho[-1]] is not None:
        caminho.append(veio_de[caminho[-1]])
    return caminho[::-1]


def direcao_entre(a, b):
    for direcao in DIRECOES:
        if vizinho(a, direcao) == b:
            return direcao
    raise ValueError(f'{a} e {b} não são vizinhas')


def comandos(caminho):
    return [direcao_entre(a, b) for a, b in zip(caminho, caminho[1:])]


def encontrar(mapa, valor):
    for pos, celula in mapa.items():
        if celula == valor:
            return pos
    return None
