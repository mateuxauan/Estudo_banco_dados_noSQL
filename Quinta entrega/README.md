# Redis - Estruturas Avançadas no Projeto

Este projeto utiliza algumas estruturas de dados avançadas do Redis: **Streams**, **HyperLogLog** e **Bloom Filter**.  
Abaixo está a explicação de cada função implementada, o comando Redis equivalente e onde ela é usada no sistema.

---

## 🔹 STREAMS
Usados para registrar **eventos de avaliações** em tempo real.

### Funções

```python
def stream_add(stream_name: str, event: dict):
    # XADD <stream> * field value ...
    redis_client.xadd(stream_name, event)
```
- Comando Redis: XADD
- O que faz: adiciona um novo evento (mensagem) em um stream.
- Uso no sistema: em POST /avaliacoes, cada vez que um usuário envia uma avaliação, ela também é registrada em um stream de eventos (avaliacoes_stream).


```python
def stream_read_latest(stream_name: str, count: int = 20):
    # XREVRANGE stream + - COUNT <count>
    return redis_client.xrevrange(stream_name, count=count)
```
- Comando Redis: XREVRANGE
- O que faz: lê os eventos mais recentes de um stream, do mais novo para o mais antigo.
- Uso no sistema: em GET /metrics/avaliacoes/recentes, para consultar as últimas avaliações registradas.
#### Motivo: 
Streams permitem auditar e monitorar eventos do sistema em tempo real, sem precisar sobrecarregar o banco MongoDB.


## 🔹 HYPERLOGLOG
Usado para contar visitas únicas em cada filme.

### Funções

```python
def hll_add(key: str, member: str):
    # PFADD key member
    return redis_client.pfadd(key, member)
```
- Comando Redis: PFADD
- O que faz: adiciona um valor (ex: IP do visitante) ao conjunto probabilístico de visitas.
- Uso no sistema: em GET /filmes/{filme_id}, cada vez que alguém abre o detalhe de um filme, o IP é registrado no HyperLogLog.


```python
def hll_count(key: str) -> int:
    # PFCOUNT key
    return redis_client.pfcount(key)
```
- Comando Redis: PFCOUNT
- O que faz: retorna a contagem aproximada de elementos únicos adicionados.
- Uso no sistema: em GET /filmes/{filme_id}, retorna o número de visitantes únicos aproximados do filme.
#### Motivo: 
HyperLogLog é ótimo para contagens de grandes volumes de visitantes únicos, com consumo mínimo de memória (apenas ~12KB, independente da quantidade de visitantes).


## 🔹 BLOOM FILTER (RedisBloom)
Usado para evitar cadastro duplicado de usuários por CPF.

### Funções

```python
def bf_reserve(filter_name: str, error_rate: float = 0.001, capacity: int = 10000):
    # cria o filtro se não existir
    try:
        redis_client.execute_command("BF.RESERVE", filter_name, error_rate, capacity)
    except redis.ResponseError as e:
        if "exists" not in str(e).lower():
            raise
```
- Comando Redis: BF.RESERVE
- O que faz: cria um filtro Bloom com capacidade e taxa de erro definida.
- Uso no sistema: chamado na inicialização para garantir que o filtro bf:usuarios_cpf exista.

```python
def bf_exists(filter_name: str, item: str) -> bool:
    # 1 se possivelmente existe, 0 se com certeza não existe
    return bool(redis_client.execute_command("BF.EXISTS", filter_name, item))
```
- Comando Redis: BF.EXISTS
- O que faz: Verifica se um CPF já existe
- Uso no sistema: em POST /usuarios, ao cadastrar um novo usuário.


```python
def bf_add(filter_name: str, item: str) -> int:
    # retorna 1 se inseriu, 0 se já existia
    return redis_client.execute_command("BF.ADD", filter_name, item)
```
- Comando Redis: BF.ADD
- O que faz: insere um item (CPF) no filtro.
- Uso no sistema: em POST /usuarios, ao cadastrar um novo usuário.
#### Motivo: 
Bloom Filters são estruturas probabilísticas que permitem verificar se um item possivelmente existe em uma coleção com altíssima eficiência. Isso reduz consultas desnecessárias ao MongoDB, acelerando cadastros.


![Busca avaliações recentes](./image/Busca-avaliacoes-recentes.png)

![busca filmes pelo ID](./image/Busca-filme-id.png)

![Cria avaliações](./image/Cria-avaliacao.png)

![logs de execução](./image/logs-execucao.png)
