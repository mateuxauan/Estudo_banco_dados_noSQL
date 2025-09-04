from fastapi import FastAPI, HTTPException, Query, Request
from bson import ObjectId
from typing import List
from db import filmes_collection, usuarios_collection, avaliacoes_collection
from schemas import FilmeCreate, UsuarioCreate, AvaliacaoCreate, AvaliacaoPublica
from fastapi.responses import JSONResponse
from bson.json_util import dumps
import json
from redis_client import get_cache, set_cache, stream_add, stream_read_latest, hll_add, hll_count, bf_add, bf_exists, bf_reserve

import time

app = FastAPI(title="Sistema de Avaliação de Filmes")

@app.on_event("startup")
def init_filters():
    try:
        bf_reserve("bf:usuarios_cpf", error_rate=0.001, capacity=100000)
        bf_reserve("bf:filmes_id", error_rate=0.001, capacity=100000)
    except Exception as e:
        print("Erro ao inicializar Bloom filters:", e)


@app.get("/filmes", response_model=List[dict])
def listar_filmes():
    filmes = list(filmes_collection.find())
    result = []
    for f in filmes:
        avals = list(avaliacoes_collection.find({"id_filme": str(f["_id"])}))
        notas = [a["nota"] for a in avals]
        avaliacoes_publicas = []

        for a in avals:
            usuario = usuarios_collection.find_one({"cpf": a["cpf_usuario"]})
            nome = usuario["nome"] if usuario else "Desconhecido"
            avaliacoes_publicas.append({
                "nome": nome,
                "nota": a["nota"],
                "comentario": a["comentario"]
            })

        media = round(sum(notas) / len(notas), 2) if notas else 0
        result.append({
            "id": str(f["_id"]),
            "nome": f["nome"],
            "autor": f["autor"],
            "genero": f["genero"],
            "avaliacoes": avaliacoes_publicas,
            "media": media,
            "quantidade_avaliacoes": len(notas)
        })
    return result


@app.get("/filmes/{filme_id}", response_model=dict)
def buscar_filme(filme_id: str, request: Request):
    filme = filmes_collection.find_one({"_id": ObjectId(filme_id)})
    if not filme:
        raise HTTPException(status_code=404, detail="Filme não encontrado")

    # 1 - registrar visita única no HyperLogLog
    visitor = request.client.host
    hll_key = f"filme:{filme_id}:visitas_unicas"
    added = hll_add(hll_key, visitor)
    visitas_unicas = hll_count(hll_key)

    print(f"🔹 [HyperLogLog] Visitante {visitor} "
          f"{'foi adicionado' if added else 'já existia'} "
          f"→ Visitas únicas aprox: {visitas_unicas}")

    # 2 - buscar avaliações do filme
    avals = list(avaliacoes_collection.find({"id_filme": filme_id}))
    notas = [a["nota"] for a in avals]
    avaliacoes_publicas = []

    for a in avals:
        usuario = usuarios_collection.find_one({"cpf": a["cpf_usuario"]})
        nome = usuario["nome"] if usuario else "Desconhecido"
        avaliacoes_publicas.append({
            "nome": nome,
            "nota": a["nota"],
            "comentario": a["comentario"]
        })

    # 3 - calcular média das avaliações
    media = round(sum(notas) / len(notas), 2) if notas else 0

    print(f"🎬 Filme {filme['nome']} retornado com {len(notas)} avaliações "
          f"(média {media})")

    # 4 - retornar dados do filme + métricas
    return {
        "id": str(filme["_id"]),
        "nome": filme["nome"],
        "autor": filme["autor"],
        "genero": filme["genero"],
        "avaliacoes": avaliacoes_publicas,
        "media": media,
        "quantidade_avaliacoes": len(notas),
        "visitas_unicas_aprox": visitas_unicas
    }


@app.get("/metrics/filmes/{filme_id}/visitas-unicas")
def visitas_unicas_filme(filme_id: str):
    hll_key = f"filme:{filme_id}:visitas_unicas"
    return {"filme_id": filme_id, "visitas_unicas_aprox": hll_count(hll_key)}



# --- Buscar filmes por nome e vai utilizar indices--- #
@app.get("/filmes/busca/nome", response_model=List[dict])
def buscar_filmes_por_nome(nome: str = Query(...)):
    filmes = list(filmes_collection.find({"nome": {"$regex": nome, "$options": "i"}}))
    result = []

    for f in filmes:
        # Se id_filme nas avaliações for ObjectId, converta assim:
        avals = list(avaliacoes_collection.find({"id_filme": str(f["_id"])}))  # ou ObjectId(f["_id"]) se for ObjectId

        notas = [a["nota"] for a in avals]
        avaliacoes_publicas = []

        for a in avals:
            usuario = usuarios_collection.find_one({"cpf": a["cpf_usuario"]})
            nome_usuario = usuario["nome"] if usuario else "Desconhecido"
            avaliacoes_publicas.append({
                "nome": nome_usuario,
                "nota": a["nota"],
                "comentario": a["comentario"]
            })

        media = round(sum(notas) / len(notas), 2) if notas else 0
        result.append({
            "id": str(f["_id"]),
            "nome": f["nome"],
            "autor": f["autor"],
            "genero": f["genero"],
            "avaliacoes": avaliacoes_publicas,
            "media": media,
            "quantidade_avaliacoes": len(notas)
        })

    return result

@app.get("/filmes/pipeline/por-genero")
def filmes_por_genero():
    start_time = time.time()  # início do temporizador

    cache_key = "filmes_por_genero"
    cached_data = get_cache(cache_key)
    if cached_data:
        elapsed = time.time() - start_time
        print(f"[FILMES POR GÊNERO] Fonte: Redis | Tempo de execução: {elapsed:.4f}s")
        return {"source": "redis", "data": cached_data}

    pipeline = [
        {"$group": {"_id": "$genero", "total": {"$sum": 1}}},
        {"$sort": {"total": -1}}
    ]
    resultado = list(filmes_collection.aggregate(pipeline))
    set_cache(cache_key, resultado, expire_seconds=60)

    elapsed = time.time() - start_time
    print(f"[FILMES POR GÊNERO] Fonte: MongoDB | Tempo de execução: {elapsed:.4f}s")
    return {"source": "mongodb", "data": resultado}


@app.get("/filmes/pipeline/top-avaliados")
def filmes_top_avaliados():
    start_time = time.time()  # início do temporizador

    cache_key = "filmes_top_avaliados"
    cached_data = get_cache(cache_key)
    if cached_data:
        elapsed = time.time() - start_time
        print(f"[TOP AVALIADOS] Fonte: Redis | Tempo de execução: {elapsed:.4f}s")
        return {"source": "redis", "data": cached_data}

    pipeline = [
        {"$addFields": {"str_id": {"$toString": "$_id"}}},
        {"$lookup": {
            "from": "avaliacoes",
            "localField": "str_id",
            "foreignField": "id_filme",
            "as": "avaliacoes"
        }},
        {"$unwind": "$avaliacoes"},
        {"$group": {
            "_id": "$_id",
            "nome": {"$first": "$nome"},
            "media_avaliacao": {"$avg": "$avaliacoes.nota"}
        }},
        {"$sort": {"media_avaliacao": -1}},
        {"$limit": 5},
        {"$project": {"_id": 0, "nome": 1, "media_avaliacao": 1}}
    ]
    resultado = list(filmes_collection.aggregate(pipeline))
    set_cache(cache_key, resultado, expire_seconds=60)

    elapsed = time.time() - start_time
    print(f"[TOP AVALIADOS] Fonte: MongoDB | Tempo de execução: {elapsed:.4f}s")
    return {"source": "mongodb", "data": resultado}



# --- Filmes --- #
@app.post("/filmes", response_model=dict)
def criar_filme(filme: FilmeCreate):
    result = filmes_collection.insert_one(filme.dict())
    return {"id": str(result.inserted_id)}

# --- Usuários --- #
@app.post("/usuarios", response_model=dict)
def criar_usuario(usuario: UsuarioCreate):
    # checagem rápida no bloom:
    if bf_exists("bf:usuarios_cpf", usuario.cpf):
        print(f"🔍 [BloomFilter] CPF {usuario.cpf} possivelmente já existe")
        # Pode existir – confirme no Mongo
        if usuarios_collection.find_one({"cpf": usuario.cpf}):
            print(f"⛔ CPF {usuario.cpf} já cadastrado no Mongo")
            raise HTTPException(status_code=400, detail="CPF já cadastrado")

    # Se passou, cadastra
    usuarios_collection.insert_one(usuario.dict())
    bf_add("bf:usuarios_cpf", usuario.cpf)
    print(f"✅ Usuário {usuario.nome} cadastrado com CPF {usuario.cpf} "
          f"→ inserido no Bloom Filter")

    return {"mensagem": "Usuário cadastrado com sucesso"}



# --- Avaliações --- #
@app.post("/avaliacoes", response_model=dict)
def adicionar_avaliacao(avaliacao: AvaliacaoCreate):
    # ... validações e insert no Mongo ...
    avaliacoes_collection.insert_one(avaliacao.dict())
    print(f"📝 Avaliação inserida no Mongo → Filme {avaliacao.id_filme}, Nota {avaliacao.nota}")

    # registra evento no stream
    evento = {
        "cpf_usuario": avaliacoes_collection.find_one({"cpf_usuario": avaliacao.cpf_usuario}) and avaliacao.cpf_usuario or "",
        "id_filme": avaliacao.id_filme,
        "nota": str(avaliacao.nota),
        "ts": str(int(time.time()))
    }
    stream_add("avaliacoes_stream", evento)
    print(f"📡 [Stream] Evento adicionado em 'avaliacoes_stream': {evento}")

    return {"mensagem": "Avaliação adicionada com sucesso"}



@app.get("/metrics/avaliacoes/recentes")
def avaliacoes_recentes(count: int = 20):
    eventos = stream_read_latest("avaliacoes_stream", count=count)
    # eventos vem como lista de tuplas (id, {fields})
    parsed = []
    for event_id, fields in eventos:
        parsed.append({"id": event_id, **{k: v for k, v in fields.items()}})

    print(f"📊 [Stream] Últimos {len(parsed)} eventos recuperados do stream")

    return {"total": len(parsed), "eventos": parsed}
