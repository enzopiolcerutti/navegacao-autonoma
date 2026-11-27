import rclpy

from .planejador import a_estrela, comandos, encontrar
from .simulador import Simulador


def main():
    rclpy.init()
    sim = Simulador('parte1')
    log = sim.get_logger()

    sim.reiniciar()
    mapa = sim.obter_mapa()
    inicio = encontrar(mapa, 'r')
    alvo = encontrar(mapa, 't')
    log.info(f'início {inicio}, alvo {alvo}')

    rota = a_estrela(mapa, inicio, alvo)
    passos = comandos(rota)
    log.info(f'rota com {len(passos)} passos: {passos}')

    pos = inicio
    for direcao in passos:
        ok, pos = sim.mover(direcao)
        if not ok:
            log.error(f'movimento {direcao} recusado em {pos}')
            break
        sim.esperar(0.05)  

    if pos == alvo:
        log.info(f'chegou no alvo em {len(passos)} passos')
    else:
        log.error(f'parou em {pos}, o alvo era {alvo}')

    sim.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
