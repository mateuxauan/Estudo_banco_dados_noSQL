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
