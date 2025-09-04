from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

# Carrega variáveis do .env
load_dotenv()

uri = os.getenv("NEO4J_URI")
user = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")
database = os.getenv("NEO4J_DATABASE", "neo4j")

# Conexão com Neo4j
driver = GraphDatabase.driver(uri, auth=(user, password))

def run_cypher(query, parameters=None):
    with driver.session(database=database) as session:
        result = session.run(query, parameters or {})
        return list(result)

print("=== SISTEMA DE RECOMENDAÇÃO - COLLABORATIVE FILTERING ===")

# 1. Remover grafo existente se houver
try:
    run_cypher("CALL gds.graph.drop('filmesGraph', false) YIELD graphName;")
    print("Grafo anterior removido")
except:
    print("Nenhum grafo anterior para remover")

# 2. Criar grafo em memória
print("Criando grafo em memória...")
result = run_cypher("""                     
CALL gds.graph.project(
  'filmesGraph',
  ['Usuario','Filme'],
  {
    Avalia: {
      type: 'Avalia',
      orientation: 'UNDIRECTED',
      properties: 'nota'
    }
  }
)
YIELD graphName, nodeCount, relationshipCount
RETURN graphName, nodeCount, relationshipCount;
""")

if result:
    print(f"Grafo criado: {result[0]['graphName']}")
    print(f"Nós: {result[0]['nodeCount']}, Relacionamentos: {result[0]['relationshipCount']}")

# 3. Executar algoritmo de Node Similarity
print("\n=== RECOMENDAÇÕES - NODE SIMILARITY ===")

recs = run_cypher("""
CALL gds.nodeSimilarity.stream(
  'filmesGraph',
  {
    topK: 5,
    similarityMetric: 'COSINE'
  }
)
YIELD node1, node2, similarity
RETURN gds.util.asNode(node1).nome AS Filme1,
       gds.util.asNode(node2).nome AS Filme2,
       similarity
ORDER BY similarity DESC
LIMIT 20;
""")

print("Filmes similares (baseado nas avaliações dos usuários):")
for i, rec in enumerate(recs, 1):
    print(f"{i:2d}. {rec['Filme1']} -> {rec['Filme2']} (similaridade: {rec['similarity']:.3f})")

# 4. Fechar driver
driver.close()
print("\n=== RECOMENDAÇÕES CONCLUÍDAS ===")