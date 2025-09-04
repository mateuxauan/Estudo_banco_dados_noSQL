from pydantic import BaseModel, Field
from typing import List, Optional

class FilmeBase(BaseModel):
    nome: str
    autor: str
    genero: str

class FilmeCreate(FilmeBase):
    pass

class UsuarioCreate(BaseModel):
    cpf: str
    nome: str

class AvaliacaoCreate(BaseModel):
    cpf_usuario: str
    id_filme: str
    nota: int = Field(..., ge=1, le=10)
    comentario: str

class AvaliacaoPublica(BaseModel):
    nome: str
    nota: int
    comentario: str
