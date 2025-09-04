# 🎬 Sistema de Avaliação de Filmes

Este projeto é uma API desenvolvida com **FastAPI** e **MongoDB** para gerenciar **filmes**, **usuários** e **avaliações**. A aplicação foi estruturada para aprendizado prático de conceitos de bancos de dados NoSQL, relacionamentos entre coleções e implementação de rotas RESTful.

---

## 📚 O que foi feito?

- Criação de um CRUD básico de **filmes**, **usuários** e **avaliações**.
- Conexão segura com MongoDB utilizando `.env`.
- Utilização de índices no campo `nome` para melhorar buscas.
- Validações de existência de usuário e filme antes de inserir avaliações.
- Cálculo da **média de avaliações** e **quantidade de votos** por filme.
- Separação entre lógica de aplicação e estrutura de banco de dados.

---

## 🔧 Tecnologias Utilizadas

- **FastAPI** — Web framework moderno e rápido.
- **MongoDB** — Banco de dados NoSQL flexível e escalável.
- **Pymongo** — Cliente Python para MongoDB.
- **Uvicorn** — Servidor ASGI para rodar a API.
- **Pydantic** — Validação e tipagem de dados.
- **dotenv** — Leitura segura de variáveis sensíveis (usuário e senha do banco).

---

## 🌐 Endpoints Disponíveis

### 📥 POST `/filmes`
Cadastra um novo filme.

### 📥 POST `/usuarios`
Cadastra um novo usuário (valida se CPF já existe).

### 📥 POST `/avaliacoes`
Adiciona uma nova avaliação (nota e comentário). Verifica se o usuário e o filme existem.

### 📤 GET `/filmes`
Lista todos os filmes com:
- Média das notas
- Total de avaliações
- Comentários públicos com nome do usuário

### 🔍 GET `/filmes/busca/nome?nome=...`
Busca filmes por nome com uso de índice (`create_index` no campo `nome`).

### 📄 GET `/filmes/{filme_id}`
Retorna os detalhes de um filme específico por ID, incluindo avaliações e estatísticas.

---

## 💡 Lógica da Aplicação

### 🎯 Índice para Otimizar Busca

Foi criado um índice em `nome` para acelerar as buscas com regex no endpoint `/filmes/busca/nome`:

```python
db.py

filmes_collection.create_index([("nome", 1)])
```

```python
main.py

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
```

![busca por nome utilizando index](./image/print.png)

![busca por nome utilizando index](./image/print2.png)