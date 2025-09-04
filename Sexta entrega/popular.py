from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
import os

load_dotenv()  # Carrega as variáveis do .env para o ambiente

db_user = os.getenv("DBUSER")      # Aqui você lê as variáveis já carregadas
db_secret = os.getenv("DBSECRET")

mongo_uri = f"mongodb+srv://{db_user}:{db_secret}@aula-nosql.l7hyvdf.mongodb.net/?retryWrites=true&w=majority&appName=aula-noSQL"


# Conexão com o MongoDB
client = MongoClient(mongo_uri)
db = client["aula-nosql"]

# Referências para as coleções
filmes_col = db["filmes"]
usuarios_col = db["usuarios"]
avaliacoes_col = db["avaliacoes"]

# Limpa coleções para rodar de novo do zero (opcional)
filmes_col.delete_many({})
usuarios_col.delete_many({})
avaliacoes_col.delete_many({})

# Filmes para inserir
filmes = [
    {"nome": "Interestelar", "autor": "Christopher Nolan", "genero": "Ficção Científica"},
    {"nome": "Matrix", "autor": "Lana e Lilly Wachowski", "genero": "Ficção Científica"},
    {"nome": "O Poderoso Chefão", "autor": "Francis Ford Coppola", "genero": "Drama"},
    {"nome": "Parasita", "autor": "Bong Joon-ho", "genero": "Thriller"},
    {"nome": "Clube da Luta", "autor": "David Fincher", "genero": "Drama/Suspense"},
    {"nome": "Os Vingadores", "autor": "Joss Whedon", "genero": "Ação/Fantasia"},
    {"nome": "Forrest Gump", "autor": "Robert Zemeckis", "genero": "Drama/Romance"},
    {"nome": "A Origem", "autor": "Christopher Nolan", "genero": "Ação/Sci-fi"},
    {"nome": "Gladiador", "autor": "Ridley Scott", "genero": "Ação/Drama"},
    {"nome": "O Senhor dos Anéis", "autor": "Peter Jackson", "genero": "Fantasia/Aventura"},
]

# Insere filmes e pega os _id
result_filmes = filmes_col.insert_many(filmes)
filmes_ids = result_filmes.inserted_ids

# Usuários para inserir
usuarios = [
    {"nome": "Lucas Ramos", "cpf": "12345678900"},
    {"nome": "Maria Silva", "cpf": "23456789012"},
    {"nome": "João Pereira", "cpf": "34567890123"},
    {"nome": "Ana Souza", "cpf": "45678901234"},
    {"nome": "Carlos Lima", "cpf": "56789012345"},
    {"nome": "Fernanda Costa", "cpf": "67890123456"},
    {"nome": "Pedro Alves", "cpf": "78901234567"},
]

result_usuarios = usuarios_col.insert_many(usuarios)
usuarios_ids = result_usuarios.inserted_ids

# Avaliações: cada uma com filme_id e usuario_id
avaliacoes = [
    {"filme_id": filmes_ids[0], "usuario_id": usuarios_ids[0], "nota": 9, "comentario": "Fantástico e profundo!"},
    {"filme_id": filmes_ids[0], "usuario_id": usuarios_ids[1], "nota": 8, "comentario": "Muito bom, recomendo."},
    {"filme_id": filmes_ids[1], "usuario_id": usuarios_ids[2], "nota": 10, "comentario": "Clássico que nunca envelhece."},
    {"filme_id": filmes_ids[2], "usuario_id": usuarios_ids[3], "nota": 9, "comentario": "Uma obra-prima do cinema."},
    {"filme_id": filmes_ids[3], "usuario_id": usuarios_ids[4], "nota": 7, "comentario": "Interessante, mas achei lento."},
    {"filme_id": filmes_ids[4], "usuario_id": usuarios_ids[5], "nota": 8, "comentario": "Narrativa muito envolvente."},
    {"filme_id": filmes_ids[5], "usuario_id": usuarios_ids[6], "nota": 7, "comentario": "Diversão garantida."},
    {"filme_id": filmes_ids[6], "usuario_id": usuarios_ids[0], "nota": 9, "comentario": "Emocionante e lindo."},
    {"filme_id": filmes_ids[7], "usuario_id": usuarios_ids[1], "nota": 8, "comentario": "Intrigante e inteligente."},
    {"filme_id": filmes_ids[8], "usuario_id": usuarios_ids[2], "nota": 7, "comentario": "Ação e drama equilibrados."},
    {"filme_id": filmes_ids[9], "usuario_id": usuarios_ids[3], "nota": 10, "comentario": "Épico e inesquecível."},
    {"filme_id": filmes_ids[1], "usuario_id": usuarios_ids[4], "nota": 9, "comentario": "Muito inovador para a época."},
    {"filme_id": filmes_ids[4], "usuario_id": usuarios_ids[5], "nota": 6, "comentario": "Gostei, mas esperava mais."},
    {"filme_id": filmes_ids[3], "usuario_id": usuarios_ids[6], "nota": 8, "comentario": "Boa crítica social."},
    {"filme_id": filmes_ids[2], "usuario_id": usuarios_ids[0], "nota": 9, "comentario": "Clássico absoluto."},
]

result_avaliacoes = avaliacoes_col.insert_many(avaliacoes)

print(f"{len(filmes)} filmes inseridos.")
print(f"{len(usuarios)} usuários inseridos.")
print(f"{len(avaliacoes)} avaliações inseridas.")
