# 🎬 API de Filmes, Usuários e Avaliações

Este é um projeto simples construído com **FastAPI** e **MongoDB** para registrar filmes, usuários e avaliações. Ideal para aprendizado de NoSQL com uma estrutura básica de rotas REST.

---

## 🚀 Funcionalidades

- Cadastro de filmes 🎞️
- Cadastro de usuários 👤
- Avaliação de filmes com nota e comentário ⭐
- Suporte a múltiplos registros de uma vez

---

## 🖼️ Estrutura Visual do Projeto

A imagem abaixo representa o relacionamento entre as coleções no MongoDB:

![Relacionamento das coleções](./image/print.png)

---

## 📦 Tecnologias

- [FastAPI](https://fastapi.tiangolo.com/)
- [MongoDB](https://www.mongodb.com/)
- [Uvicorn](https://www.uvicorn.org/)
- [Pydantic](https://docs.pydantic.dev/)

---

## 📂 Endpoints principais

### ➕ POST `/filmes`

Cadastra um ou mais filmes:

```json
[
  {
    "titulo": "Matrix",
    "genero": "Ficção Científica",
    "ano": 1999
  }
]
```
