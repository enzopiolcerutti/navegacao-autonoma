import rclpy

from .explorador import Explorador
from .planejador import a_estrela, comandos, encontrar
from .simulador import Simulador

OPOSTA = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}


def salvar_csv(mapa, arquivo):
    linhas = [p[0] for p in mapa]
    colunas = [p[1] for p in mapa]
    with open(arquivo, 'w') as f:
        for i in range(min(linhas), max(linhas) + 1):
            linha = [mapa.get((i, j), '?') for j in range(min(colunas), max(colunas) + 1)]
            f.write(','.join(linha) + '\n')


def main():
    rclpy.init()
    sim = Simulador('parte2')
    log = sim.get_logger()
    sim.reiniciar()

    exp = Explorador()
    exp.registrar(sim.ler_sensores())
    deslocamento = None  

    while True:
        direcao, destino = exp.proximo()
        if direcao is None:
            break
        ok, pos_sim = sim.mover(direcao)
        exp.andou(destino, ok)
        if not ok:
            continue
        deslocamento = (pos_sim[0] - exp.pos[0], pos_sim[1] - exp.pos[1])

        leitura = sim.ler_sensores()
        while leitura[OPOSTA[direcao]] == 'b':
            leitura = sim.ler_sensores()
        exp.registrar(leitura)

    log.info(f'exploração terminou: {exp.movimentos} movimentos, '
             f'{len(exp.mapa)} células conhecidas')
    salvar_csv(exp.mapa, 'mapa_descoberto.csv')

    if exp.alvo is None:
        log.error('não achei o alvo')
        return

    rota = a_estrela(exp.mapa, (0, 0), exp.alvo)
    passos = comandos(rota)
    log.info(f'rota pelo mapa descoberto: {len(passos)} passos')


    real = sim.obter_mapa()
    erradas = 0
    for (i, j), celula in exp.mapa.items():
        no_real = real.get((i + deslocamento[0], j + deslocamento[1]))
        if no_real == 'r':
            no_real = 'f'  
        if no_real != celula:
            erradas += 1
    log.info(f'células do mapa descoberto diferentes do mapa real: {erradas}')

    passos_p1 = comandos(a_estrela(real, encontrar(real, 'r'), encontrar(real, 't')))
    if passos == passos_p1:
        log.info('mesma rota da parte 1')
    else:
        log.error(f'rota diferente da parte 1 ({len(passos_p1)} passos)')

    pos = None
    for direcao in passos:
        ok, pos = sim.mover(direcao)
        sim.esperar(0.05)
    alvo_real = (exp.alvo[0] + deslocamento[0], exp.alvo[1] + deslocamento[1])
    if pos == alvo_real:
        log.info('chegou no alvo usando só o mapa descoberto')
    else:
        log.error(f'parou em {pos}, o alvo era {alvo_real}')

    sim.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
