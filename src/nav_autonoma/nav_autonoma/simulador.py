import time

import rclpy
from cg_interfaces.msg import RobotSensors
from cg_interfaces.srv import GetMap, MoveCmd, Reset
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from .explorador import SENSORES


class Simulador(Node):
   
    def __init__(self, nome):
        super().__init__(nome)
        self.cli_mover = self.create_client(MoveCmd, '/move_command')
        self.cli_mapa = self.create_client(GetMap, '/get_map')
        self.cli_reset = self.create_client(Reset, '/reset')
        for cliente in (self.cli_mover, self.cli_mapa, self.cli_reset):
            while not cliente.wait_for_service(timeout_sec=1.0):
                self.get_logger().info(f'esperando {cliente.srv_name}, o simulador está aberto?')

        self.leitura = None
        self.n_leituras = 0
        self.create_subscription(RobotSensors, '/culling_games/robot_sensors', self.ao_receber_sensores, qos_profile_sensor_data)

    def chamar(self, cliente, requisicao):
        futuro = cliente.call_async(requisicao)
        rclpy.spin_until_future_complete(self, futuro, timeout_sec=30.0)
        if not futuro.done():
            raise TimeoutError(f'{cliente.srv_name} não respondeu')
        return futuro.result()

    def mover(self, direcao):
        req = MoveCmd.Request()
        req.direction = direcao
        resp = self.chamar(self.cli_mover, req)
        return resp.success, (int(resp.robot_pos[0]), int(resp.robot_pos[1]))

    def obter_mapa(self):
        resp = self.chamar(self.cli_mapa, GetMap.Request())
        colunas = int(resp.occupancy_grid_shape[1])
        return {(i // colunas, i % colunas): c for i, c in enumerate(resp.occupancy_grid_flattened)}

    def reiniciar(self):
        req = Reset.Request()
        req.is_random = False
        req.map_name = ''
        self.chamar(self.cli_reset, req)
        self.esperar(1.0)  

    def ao_receber_sensores(self, msg):
        self.leitura = {nome: getattr(msg, nome) for nome in SENSORES}
        self.n_leituras += 1

    def ler_sensores(self):
        alvo = self.n_leituras + 3
        while self.n_leituras < alvo:
            rclpy.spin_once(self, timeout_sec=0.1)
        return dict(self.leitura)

    def esperar(self, segundos):
        fim = time.time() + segundos
        while time.time() < fim:
            rclpy.spin_once(self, timeout_sec=0.05)
