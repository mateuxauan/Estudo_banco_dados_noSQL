from fastapi import FastAPI, HTTPException, Query
from bson import ObjectId
from typing import List
from db import filmes_collection, usuarios_collection, avaliacoes_collection
from schemas import FilmeCreate, UsuarioCreate, AvaliacaoCreate, AvaliacaoPublica
from fastapi.responses import JSONResponse
from bson.json_util import dumps
import json
from redis_client import get_cache, set_cache
import time

app = FastAPI(title="Sistema de Avaliação de Filmes")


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
def buscar_filme(filme_id: str):
    filme = filmes_collection.find_one({"_id": ObjectId(filme_id)})
    if not filme:
        raise HTTPException(status_code=404, detail="Filme não encontrado")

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

    media = round(sum(notas) / len(notas), 2) if notas else 0

    return {
        "id": str(filme["_id"]),
        "nome": filme["nome"],
        "autor": filme["autor"],
        "genero": filme["genero"],
        "avaliacoes": avaliacoes_publicas,
        "media": media,
        "quantidade_avaliacoes": len(notas)
    }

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
    if usuarios_collection.find_one({"cpf": usuario.cpf}):
        raise HTTPException(status_code=400, detail="CPF já cadastrado")
    usuarios_collection.insert_one(usuario.dict())
    return {"mensagem": "Usuário cadastrado com sucesso"}

# --- Avaliações --- #
@app.post("/avaliacoes", response_model=dict)
def adicionar_avaliacao(avaliacao: AvaliacaoCreate):
    usuario = usuarios_collection.find_one({"cpf": avaliacao.cpf_usuario})
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    filme = filmes_collection.find_one({"_id": ObjectId(avaliacao.id_filme)})
    if not filme:
        raise HTTPException(status_code=404, detail="Filme não encontrado")

    avaliacoes_collection.insert_one(avaliacao.dict())
    return {"mensagem": "Avaliação adicionada com sucesso"}
