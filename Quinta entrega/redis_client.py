import os
import redis
import json
from dotenv import load_dotenv

# Carregar variáveis do .env
load_dotenv()

# Pegar do .env
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_USERNAME = os.getenv("REDIS_USERNAME")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")

# Criar cliente Redis
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=int(REDIS_PORT),
    username=REDIS_USERNAME,
    password=REDIS_PASSWORD,
    decode_responses=True  # Para trabalhar com strings ao invés de bytes
)

# Testar conexão
try:
    redis_client.set("teste", "funcionou!", ex=10)  # expira em 10 segundos
    valor = redis_client.get("teste")
    print("Conexão bem sucedida! Valor salvo:", valor)
except Exception as e:
    print("Erro ao conectar no Redis:", e)

def set_cache(key: str, data, expire_seconds: int = 60):
    """
    Salva no Redis com expiração
    """
    redis_client.setex(key, expire_seconds, json.dumps(data))

def get_cache(key: str):
    """
    Recupera do Redis
    """
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None


# --- STREAMS ---
def stream_add(stream_name: str, event: dict):
    # XADD <stream> * field value ...
    redis_client.xadd(stream_name, event)

def stream_read_latest(stream_name: str, count: int = 20):
    # XREVRANGE stream + - COUNT <count> (pega do mais novo pro mais antigo)
    return redis_client.xrevrange(stream_name, count=count)


# --- HYPERLOGLOG ---
def hll_add(key: str, member: str):
    # PFADD key member
    return redis_client.pfadd(key, member)

def hll_count(key: str) -> int:
    # PFCOUNT key
    return redis_client.pfcount(key)

# --- BLOOM FILTER (RedisBloom) ---
def bf_reserve(filter_name: str, error_rate: float = 0.001, capacity: int = 10000):
    # cria o filtro se não existir
    try:
        redis_client.execute_command("BF.RESERVE", filter_name, error_rate, capacity)
    except redis.ResponseError as e:
        # já existe / ignore
        if "exists" not in str(e).lower():
            raise

def bf_add(filter_name: str, item: str) -> int:
    # retorna 1 se inseriu, 0 se já existia
    return redis_client.execute_command("BF.ADD", filter_name, item)

def bf_exists(filter_name: str, item: str) -> bool:
    # 1 se possivelmente existe, 0 se com certeza não existe
    return bool(redis_client.execute_command("BF.EXISTS", filter_name, item))