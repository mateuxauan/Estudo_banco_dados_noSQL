from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()  # Carrega as variáveis do .env para o ambiente

db_user = os.getenv("DBUSER")      # Aqui você lê as variáveis já carregadas
db_secret = os.getenv("DBSECRET")

mongo_uri = f"mongodb+srv://{db_user}:{db_secret}@aula-nosql.l7hyvdf.mongodb.net/?retryWrites=true&w=majority&appName=aula-noSQL"


client = MongoClient(mongo_uri)
db = client["minio_imdb"]

filmes_collection = db["filmes"]
usuarios_collection = db["usuarios"]
avaliacoes_collection = db["avaliacoes"]

# CRIA O ÍNDICE NO CAMPO "nome"
filmes_collection.create_index([("nome", 1)])