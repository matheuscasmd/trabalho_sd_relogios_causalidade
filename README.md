# Relógios Lógicos em Sistemas Distribuídos

Simulação de relógios de Lamport e relógios vetoriais utilizando Python, Docker e Docker Compose.

## 1. Objetivo

Este projeto tem como propósito demonstrar, de forma prática, como processos distribuídos podem representar a ordem lógica dos eventos e identificar relações de causalidade sem depender de um relógio físico global.

Três processos independentes executam eventos internos e trocam mensagens HTTP de maneira assíncrona. Cada processo mantém seu próprio relógio de Lamport e relógio vetorial, atualizados a cada evento. Os resultados são exibidos no terminal, permitindo observar a evolução dos relógios, a propagação de informações causais e a ocorrência de eventos concorrentes.

## 2. Tecnologias utilizadas

- **Python 3.12:** implementação dos processos e dos algoritmos de relógios lógicos.
- **Docker:** isolamento dos processos em contêineres.
- **Docker Compose:** construção e gerenciamento dos três serviços.
- **HTTP e JSON:** comunicação e representação das mensagens.
- **Threading:** execução concorrente de atividades, envios e recebimentos.

O código utiliza apenas módulos da biblioteca padrão do Python, não sendo necessário instalar pacotes via `pip`.

## 3. Estrutura do projeto

Organize os arquivos da seguinte forma:

```text
projeto/
├── app.py
├── Dockerfile
├── docker-compose.yaml
└── README.md
```

| Arquivo | Responsabilidade |
| --- | --- |
| `app.py` | Implementa os relógios lógicos, a geração de eventos, o envio e o recebimento de mensagens. |
| `Dockerfile` | Define a imagem Python 3.12-slim e o comando de inicialização da aplicação. |
| `docker-compose.yaml` | Configura os três processos, suas variáveis de ambiente e os endereços dos demais serviços. |
| `README.md` | Documentação e guia de utilização do projeto. |

> **Importante:** o arquivo originalmente disponibilizado como `gemini-code-1797357587095.txt` deve ser renomeado para `Dockerfile`, sem extensão. O Compose utiliza `build: .` e espera encontrar esse arquivo no diretório de construção.

## 4. Arquitetura

Cada contêiner executa uma instância do mesmo programa (`app.py`), mas possui identificação, relógios e estado próprios.

```mermaid
flowchart TD
    P1["P1 · proc_p1 · ID 0"]
    P2["P2 · proc_p2 · ID 1"]
    P3["P3 · proc_p3 · ID 2"]
    P1 <-->|HTTP| P2
    P2 <-->|HTTP| P3
    P3 <-->|HTTP| P1
```

| Processo | Serviço | Contêiner | Endereço interno |
| --- | --- | --- | --- |
| P1 | `p1` | `proc_p1` | `http://p1:8000` |
| P2 | `p2` | `proc_p2` | `http://p2:8000` |
| P3 | `p3` | `proc_p3` | `http://p3:8000` |

Os processos se comunicam pela rede padrão criada pelo Docker Compose, utilizando os nomes dos serviços como endereços. Todos escutam na porta TCP 8000 dentro de seus respectivos contêineres. Não há publicação de portas para a máquina hospedeira na configuração fornecida.

### 4.1. Tipos de eventos

| Evento | Descrição |
| --- | --- |
| `INTERNO` | Atividade realizada localmente, sem comunicação com outros processos. |
| `ENVIO` | Atualização dos relógios e tentativa de envio de uma mensagem a outro processo. |
| `RECEBIMENTO` | Processamento de uma mensagem recebida e incorporação de seus relógios. |

Cada processo aguarda inicialmente `2 + PROC_ID * 0.5` segundos. Depois, gera eventos em intervalos aleatórios de 1,5 a 4 segundos, com 45% de probabilidade de evento interno e 55% de envio quando existem pares configurados. O destinatário é selecionado aleatoriamente.

O recebimento possui um atraso artificial de 0,1 a 1,2 segundo, aplicado no servidor, para favorecer a observação da concorrência.

## 5. Fundamentação teórica

### 5.1. Relógio de Lamport

Cada processo mantém um contador inteiro `L`, inicialmente igual a zero.

- **Evento interno ou envio:** `L = L + 1`.
- **Recebimento:** `L = max(L_local, L_remoto) + 1`.

Se um evento A aconteceu antes de B no sentido causal (relação *happened-before*), então `L(A) < L(B)`. Entretanto, a desigualdade isolada não prova que A causou B. O relógio de Lamport também não identifica concorrência de maneira inequívoca.

### 5.2. Relógio vetorial

Cada processo mantém um vetor com uma posição para cada participante, inicialmente `[0, 0, 0]`.

| Posição | Processo |
| --- | --- |
| 0 | P1 |
| 1 | P2 |
| 2 | P3 |

Em um evento interno ou envio, somente a posição do próprio processo é incrementada. No recebimento, o processo calcula o máximo componente a componente entre o vetor local e o recebido e, em seguida, incrementa sua própria posição.

Para comparar dois eventos A e B:

- A precede causalmente B quando todos os componentes de `V(A)` são menores ou iguais aos correspondentes de `V(B)` e pelo menos um é estritamente menor.
- Os eventos são concorrentes quando nenhum dos vetores precede o outro e eles são incomparáveis componente a componente.

Exemplo: `[2, 0, 0]` e `[0, 3, 0]` representam eventos concorrentes. Já `[2, 0, 0]` precede `[2, 3, 0]`.

### 5.3. Comparação

| Característica | Lamport | Vetorial |
| --- | --- | --- |
| Representação | Inteiro | Vetor de inteiros |
| Espaço por relógio | O(1) | O(N) |
| Identifica precedência causal de forma precisa | Não | Sim, por comparação vetorial |
| Permite distinguir eventos concorrentes | Não, isoladamente | Sim |
| Atualização no recebimento | Máximo entre dois inteiros + 1 | Máximo componente a componente e incremento local |

## 6. Como executar

### 6.1. Pré-requisitos

- Docker instalado e em execução.
- Docker Compose v2 disponível.
- Todos os arquivos do projeto no mesmo diretório.

Verifique a instalação:

```bash
docker --version
docker compose version
```

### 6.2. Preparar os arquivos

Se o arquivo de construção ainda possuir o nome original, renomeie-o.

Linux/macOS:

```bash
mv gemini-code-1797357587095.txt Dockerfile
```

Windows (PowerShell):

```powershell
Rename-Item gemini-code-1797357587095.txt Dockerfile
```

Abra o terminal no diretório do projeto. Para verificar a configuração do Compose:

```bash
docker compose config
```

### 6.3. Iniciar a simulação

```bash
docker compose up --build
```

Esse comando constrói as imagens, cria a rede e inicia os três contêineres. Os logs são exibidos diretamente no terminal. A simulação continua indefinidamente até ser interrompida.

Para executar em segundo plano:

```bash
docker compose up --build -d
```

### 6.4. Acompanhar a execução

```bash
# Consultar o estado dos serviços
docker compose ps

# Acompanhar todos os logs
docker compose logs -f

# Acompanhar apenas P1
docker compose logs -f p1

# Exibir timestamps dos logs
docker compose logs -f -t
```

### 6.5. Encerrar ou reiniciar

Pressione `Ctrl+C` para interromper a execução em primeiro plano. Para remover os contêineres e a rede do projeto:

```bash
docker compose down
```

Para reiniciar os processos com os relógios zerados:

```bash
docker compose restart
```

Para reconstruir a imagem após alterações no `app.py` ou no `Dockerfile`:

```bash
docker compose up --build
```

## 7. Interpretando os resultados

O exemplo abaixo é ilustrativo, não uma captura de uma execução real. O espaçamento foi simplificado para facilitar a leitura.

```text
[P1] tipo=INTERNO     | msg=-     | L=1 | V_antes=[0, 0, 0] -> V_depois=[1, 0, 0]
[P2] tipo=INTERNO     | msg=-     | L=1 | V_antes=[0, 0, 0] -> V_depois=[0, 1, 0]
[P1] tipo=ENVIO       | msg=P1#m1 | L=2 | V_antes=[1, 0, 0] -> V_depois=[2, 0, 0]
[P2] tipo=RECEBIMENTO | msg=P1#m1 | L=3 | V_antes=[0, 1, 0] -> V_depois=[2, 2, 0]
```

| Campo | Significado |
| --- | --- |
| `[P1]` | Processo responsável pelo evento. |
| `tipo` | Tipo de evento executado. |
| `msg` | Identificador da mensagem, ou `-` em eventos internos. |
| `L` | Valor do relógio de Lamport após o evento. |
| `V_antes` | Estado do relógio vetorial antes do evento. |
| `V_depois` | Estado do relógio vetorial após o evento. |

No exemplo, os primeiros eventos de P1 e P2 são concorrentes. P1 envia a mensagem `P1#m1` com Lamport 2 e vetor `[2, 0, 0]`. Ao recebê-la, P2 atualiza seu relógio de Lamport para `max(1, 2) + 1 = 3` e calcula o máximo vetorial `[2, 1, 0]`, incrementando a posição 1 para obter `[2, 2, 0]`.

### Roteiro de observação

1. Identifique eventos internos em processos diferentes e compare seus vetores.
2. Localize um evento `ENVIO` e seu `RECEBIMENTO` correspondente pelo campo `msg`.
3. Verifique se o relógio de Lamport do recebimento é maior que o do envio.
4. Compare os vetores de envio e recebimento para verificar a precedência causal.
5. Procure pares de vetores incomparáveis para identificar concorrência.

A sequência exibida nos logs pode variar entre execuções. A ordem de impressão agregada pelo Docker não substitui a comparação dos relógios lógicos para estabelecer causalidade.

## 8. Organização do código

| Função ou classe | Responsabilidade |
| --- | --- |
| `log_event()` | Exibe o tipo, o identificador da mensagem e os estados dos relógios. |
| `local_or_send_step()` | Incrementa Lamport e o componente local do vetor; registra o evento e retorna cópias dos relógios. |
| `receive_step()` | Combina os relógios locais e remotos e registra o recebimento. |
| `send_message()` | Serializa e envia uma mensagem JSON via HTTP POST; registra falhas de envio. |
| `activity_loop()` | Gera continuamente eventos internos ou envios aleatórios. |
| `Handler.do_POST()` | Processa requisições ao endpoint `/msg`, simula atraso e atualiza os relógios. |
| `Handler.log_message()` | Suprime os logs HTTP padrão. |
| `ThreadingHTTPServer` | Permite o atendimento concorrente de requisições HTTP. |

O `threading.Lock` protege as atualizações do estado compartilhado entre threads de um mesmo processo. Os envios utilizam threads daemon para não bloquear o ciclo principal de atividades. Cada mensagem transporta cópias dos relógios obtidas no evento de envio.

### 8.1. Formato das mensagens

As mensagens são enviadas por `POST /msg`, com cabeçalho `Content-Type: application/json`.

Exemplo ilustrativo:

```json
{
  "msg_id": "P1#m1",
  "from": "P1",
  "lamport": 2,
  "vector": [2, 0, 0]
}
```

O receptor utiliza `msg_id`, `lamport` e `vector` para registrar e processar o evento. Em caso de sucesso, retorna HTTP 200 com corpo `ok`. Outros caminhos solicitados por POST retornam HTTP 404.

## 9. Configuração e expansão

As variáveis de ambiente são definidas no `docker-compose.yaml`.

| Variável | Descrição | Exemplo |
| --- | --- | --- |
| `PROC_ID` | Índice do processo no vetor, começando em zero. | `"0"` |
| `PROC_NAME` | Nome utilizado nos logs e identificadores. | `"P1"` |
| `N_PROCS` | Número total de processos e tamanho do vetor. | `"3"` |
| `PEERS` | URLs dos demais processos, separadas por vírgulas. | `"http://p2:8000,http://p3:8000"` |

### Adicionando um quarto processo

Para expandir a simulação de três para quatro processos:

1. Altere `N_PROCS` para `"4"` em todos os serviços.
2. Adicione `http://p4:8000` à lista `PEERS` dos três serviços existentes.
3. Acrescente o serviço abaixo dentro de `services:`:

```yaml
  p4:
    build: .
    container_name: proc_p4
    environment:
      PROC_ID: "3"
      PROC_NAME: "P4"
      N_PROCS: "4"
      PEERS: "http://p1:8000,http://p2:8000,http://p3:8000"
```

4. Recrie todos os contêineres para garantir que os vetores tenham a mesma dimensão:

```bash
docker compose down
docker compose up --build
```

Todos os processos devem possuir IDs únicos e contíguos no intervalo de 0 a `N_PROCS - 1`. Não basta utilizar `docker compose up --scale`, pois as réplicas herdariam o mesmo ID e configuração.

## 10. Solução de problemas

| Problema | Possível solução |
| --- | --- |
| Dockerfile não encontrado | Confirme o nome `Dockerfile`, sem extensão, no diretório do projeto. |
| Docker não está em execução | Inicie o Docker Desktop ou o serviço Docker. |
| Falha ao enviar mensagens | Verifique se os serviços estão ativos com `docker compose ps` e confira `PEERS`. |
| Erro de índice no vetor | Confirme a consistência de `N_PROCS`, dos IDs e das dimensões dos vetores. |
| Alterações no código não aparecem | Execute `docker compose up --build` para reconstruir a imagem. |

## 11. Limitações e possibilidades de extensão

A implementação possui finalidade didática e não constitui um serviço distribuído preparado para produção.

- Os eventos são aleatórios, sem semente fixa ou quantidade máxima configurada.
- O estado dos relógios não é persistido e é perdido quando o processo reinicia.
- Não há descoberta dinâmica de processos; a configuração é estática.
- O envio possui timeout de 3 segundos e não implementa retransmissão automática ou deduplicação. Um registro de `ENVIO` não garante entrega.
- Não há autenticação, criptografia HTTPS ou validação robusta do conteúdo recebido.
- A pausa inicial não garante que todos os serviços estejam prontos; não há healthcheck configurado.
- Não há classificação automática de pares de eventos concorrentes nem exportação estruturada dos logs.

Possíveis extensões incluem geração de eventos determinísticos, exportação para CSV/JSON, visualização de diagramas espaço-temporais, análise automática de causalidade e implementação de mecanismos de tolerância a falhas.

## 12. Referências conceituais

- Lamport, L. (1978). *Time, Clocks, and the Ordering of Events in a Distributed System*. Communications of the ACM, 21(7), 558–565.
- Fidge, C. J. (1988). *Timestamps in Message-Passing Systems That Preserve the Partial Ordering*.
- Mattern, F. (1989). *Virtual Time and Global States of Distributed Systems*.

---

**Finalidade:** estudo e experimentação dos conceitos de ordenação lógica, causalidade e concorrência em sistemas distribuídos.
