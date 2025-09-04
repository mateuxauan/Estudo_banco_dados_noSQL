# Sistema de Recomendação com Neo4j GDS

## Objetivo
Implementar um sistema de recomendação de filmes usando collaborative filtering para sugerir filmes similares baseado no histórico de avaliações dos usuários.

## Algoritmo Utilizado
**Node Similarity** do Neo4j Graph Data Science (GDS):
- Analisa conexões entre usuários e filmes através das relações de avaliação
- Calcula similaridades usando métrica COSINE
- Identifica filmes frequentemente avaliados pelos mesmos usuários

## Como Funciona
O sistema responde à pergunta: 
*"Usuários que gostaram deste filme também gostaram de quais outros filmes?"*

### Exemplo de Recomendações Geradas:

![logs de execução](./image/exec.png)


## Código Principal
```python
# Algoritmo de Node Similarity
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
LIMIT 20
```