# Navegação autônoma

Ponderada do Módulo 8. Um robô num labirinto em grid (simulador [culling_games](https://github.com/rmnicola/culling_games), ROS 2 + pygame) precisa chegar no alvo.

- **Parte 1:** o robô recebe o mapa completo, calcula a melhor rota e anda até o alvo.
- **Parte 2:** o robô começa sem mapa, explora usando só o sensor, monta o mapa
  e mostra que com esse mapa dá para fazer a mesma rota da parte 1.

O código está no pacote [`src/nav_autonoma`](src/nav_autonoma).

## Como rodar

Precisa de ROS 2 (usei o Humble), `colcon` e `pygame`.

```bash
git clone https://github.com/enzopiolcerutti/navegacao-autonoma.git
cd navegacao-autonoma
git clone https://github.com/rmnicola/culling_games src/culling_games
colcon build
source install/setup.bash
```

Terminal 1 (simulador):

```bash
ros2 run cg maze --map 1.csv
```

Terminal 2 (fazer `source install/setup.bash` antes):

```bash
ros2 run nav_autonoma parte1
ros2 run nav_autonoma parte2
```

Os dois nós dão reset no labirinto antes de começar, então dá para rodar um
depois do outro sem fechar o simulador.

## Organização

| Arquivo | O que faz |
|---|---|
| `planejador.py` | direções, A* e conversão de rota em comandos |
| `explorador.py` | lógica da exploração da parte 2 (DFS), sem ROS |
| `simulador.py` | nó ROS: chama os serviços e lê o tópico do sensor |
| `parte1.py` / `parte2.py` | os dois executáveis |

Comunicação com o simulador:

- **Serviços** (`/move_command`, `/get_map`, `/reset`): usados para agir. São pergunta e resposta, e eu preciso da resposta do movimento antes de mandar o próximo, porque ela diz se o passo deu certo e onde o robô ficou.
- **Tópico** (`/culling_games/robot_sensors`): usado para perceber. O simulador publica a cada 10 ms as 8 células em volta do robô. Usei o mesmo QoS do publicador (best effort), já que perder uma leitura não importa.

## Parte 1: navegação com mapa

**Posição inicial e final:** o `/get_map` devolve o grid inteiro, então é só procurar a célula `'r'` (robô, início) e a `'t'` (alvo, fim). No `1.csv` o início é `(1, 1)` e o alvo `(14, 14)`, em `(linha, coluna)`. No final eu comparo a posição que o último `/move_command` devolveu com a do alvo.

**Planejamento:** tratei o labirinto como um grafo, onde cada célula livre é um nó ligado às vizinhas de cima, baixo, esquerda e direita, todas com custo 1.

- Como todo passo custa igual, uma BFS já acharia a rota mais curta.
- Usei **A\*** com distância de Manhattan porque ele acha a mesma rota ótima olhando menos células, já que prioriza as que estão mais perto do alvo. A heurística nunca passa do custo real (o robô só anda em 4 direções), então a rota continua sendo ótima.
- Paredes nunca entram na busca e uma célula que já foi alcançada por um caminho igual ou menor não é aberta de novo.
- A rota é calculada inteira antes de andar: o mapa é completo e não muda, então não tem por que replanejar.

**Execução:** a rota (lista de células) vira uma lista de comandos (`up`, `down`, `left`, `right`) mandados um por vez pelo `/move_command`. Se algum for recusado o nó para.

## Parte 2: mapeamento

**Posição:** o robô não sabe onde está, então a posição inicial vira `(0, 0)`. A cada movimento aceito eu somo o deslocamento do comando (odometria). Se o movimento for recusado a posição não muda. O `target_pos` que o simulador manda não é usado, o alvo tem que ser achado pelo sensor.

**Como o mapa é montado:**

1. Em cada parada leio o sensor e guardo as 8 células em volta num dicionário `(linha, coluna) -> célula`.
2. Para escolher para onde ir uso **busca em profundidade (DFS)**: se tem uma célula livre do lado que ainda não visitei, vou para ela. Se não tem (beco sem saída), volto um passo pelo caminho de onde vim e tento de novo.
3. Escolhi DFS e não BFS porque o robô anda de verdade. Na BFS ele teria que ficar indo e voltando entre partes distantes do labirinto. Na DFS ele termina um corredor antes de ir para o próximo, e cada célula é percorrida no máximo duas vezes (ida e volta).
4. Ficam de fora: paredes, células já visitadas (para não andar em círculo) e o alvo, que é anotado no mapa mas não é visitado na exploração.
5. Quando não sobra nenhuma célula livre para visitar, o labirinto está mapeado. Como a DFS volta pelo mesmo caminho, o robô termina de novo no início. O mapa é salvo em `mapa_descoberto.csv`.

**Comprovação:** depois de explorar, o nó

1. calcula a rota até o alvo usando só o mapa descoberto (A\*, com célula desconhecida contando como parede);
2. só então chama o `/get_map`, como gabarito, e calcula a rota da parte 1;
3. confere se o mapa descoberto bate com o real e se as duas rotas são iguais;
4. executa a rota no simulador e confirma que chegou no alvo.

### Problemas que apareceram

| Problema | Como resolvi |
|---|---|
| Quando o robô pisa no alvo o jogo acaba e o simulador recusa todos os movimentos seguintes, o que travaria a exploração. | O alvo é anotado quando aparece no sensor, mas a exploração não entra nele. Só a rota final entra. |
| Logo depois de um movimento ainda podem chegar leituras do sensor de antes dele. | Espero 3 mensagens novas e, se a célula de onde vim aparece como parede (impossível), descarto e leio de novo. |
| O `/reset` só é aplicado no próximo frame do pygame. | Espero 1 s depois do reset. |
| Movimento recusado. | A célula vira parede no mapa e o robô tenta outra opção. |
| Serviço sem resposta. | Timeout de 30 s com erro. Não mando de novo, porque se fosse um movimento o robô andaria duas casas. |

