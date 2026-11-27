from .planejador import DIRECOES, direcao_entre, vizinho

SENSORES = {
    'up': (-1, 0),
    'down': (1, 0),
    'left': (0, -1),
    'right': (0, 1),
    'up_left': (-1, -1),
    'up_right': (-1, 1),
    'down_left': (1, -1),
    'down_right': (1, 1),
}


class Explorador:

    def __init__(self):
        self.pos = (0, 0)
        self.mapa = {(0, 0): 'f'}
        self.visitados = {(0, 0)}
        self.caminho = [(0, 0)] 
        self.alvo = None
        self.movimentos = 0

    def registrar(self, leitura):
        for nome, (dl, dc) in SENSORES.items():
            celula = (self.pos[0] + dl, self.pos[1] + dc)
            self.mapa[celula] = leitura[nome]
            if leitura[nome] == 't':
                self.alvo = celula

    def proximo(self):
        for direcao in DIRECOES:
            prox = vizinho(self.pos, direcao)
            if self.mapa.get(prox) == 'f' and prox not in self.visitados:
                return direcao, prox
        if len(self.caminho) > 1:
            anterior = self.caminho[-2]
            return direcao_entre(self.pos, anterior), anterior
        return None, None

    def andou(self, destino, sucesso):
        if not sucesso:
            self.mapa[destino] = 'b' 
            return
        self.movimentos += 1
        if destino in self.visitados:
            self.caminho.pop() 
        else:
            self.visitados.add(destino)
            self.caminho.append(destino)
        self.pos = destino
