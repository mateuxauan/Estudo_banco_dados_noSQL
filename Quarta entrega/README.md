# ⚡ Integração com Redis Cloud para Cache no Sistema de Avaliação de Filmes

Este projeto foi incrementado com a implementação de **cache utilizando Redis Cloud**, permitindo otimizar consultas frequentes e reduzir a carga sobre o MongoDB.

---

## 🎯 Objetivo

O Redis é um banco de dados em memória extremamente rápido, ideal para **armazenar resultados temporários de consultas**.  

No sistema, criamos funções que:

- Salvam resultados de consultas no Redis com **tempo de expiração configurável**  
- Recuperam dados diretamente do cache quando disponíveis  
- Reduzem a necessidade de acessar o MongoDB repetidamente para os mesmos dados  

Com isso, as consultas ficam **mais rápidas** e o banco de dados é **menos sobrecarregado**.

---

## 🚀 Funcionalidades implementadas

### 1. Salvando dados no cache
- Usa `set_cache(key, data, expire_seconds)`
- Armazena o resultado da consulta em Redis
- Define um **tempo de expiração** (exemplo: 60 segundos)

```python
def set_cache(key: str, data, expire_seconds: int = 60):
    redis_client.setex(key, expire_seconds, json.dumps(data))
```

### 2. Recuperando dados do cache
- Usa get_cache(key)
- Busca no Redis antes de ir ao MongoDB
- Retorna None se não existir no cache

```python
def get_cache(key: str):
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None
```

### 3. Exemplo de uso nos endpoints
- Primeiro verifica se os dados estão no cache
- Se não estiverem, consulta o MongoDB e salva no Redis

```python
@app.get("/filmes/cache/{nome}")
def buscar_filme(nome: str):
    cache_key = f"filme:{nome}"
    filme = get_cache(cache_key)

    if not filme:
        filme = filmes_collection.find_one({"nome": nome}, {"_id": 0})
        if filme:
            set_cache(cache_key, filme, expire_seconds=120)

    return filme
```

## Exemplos de execução

### Consulta sem cache (primeira vez)
- O sistema busca no MongoDB e salva no Redis.
- Tempo de resposta maior.

### Consulta com cache (segunda vez)
- O sistema busca direto no Redis.
- Resposta instantânea.

![Busca sem Cache](./image/por-genero-sem-cache.png)

![Busca com Cache](./image/por-genero-com-cache.png)

![Busca sem Cache](./image/top-avaliados-sem-cache.png)

![Busca com Cache](./image/top-avaliados-com-cache.png)

![Comparativo Tempo de Execução](./image/print-tempo-execucao.png)