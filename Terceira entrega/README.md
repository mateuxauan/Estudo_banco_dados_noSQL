# 📊 Operações com Aggregation Pipeline no Sistema de Avaliação de Filmes

Este projeto foi incrementado com a implementação de **2 operações que utilizam múltiplos estágios do aggregation pipeline do MongoDB** para consultas mais poderosas e eficientes.

---

## 🎯 Objetivo

O MongoDB permite processar dados complexos com seu recurso de *aggregation pipeline*, que executa uma sequência de estágios para filtrar, transformar e agregar documentos. 

No sistema, criamos endpoints que:

- Unem dados de múltiplas coleções (`filmes` e `avaliacoes`)
- Calculam médias das avaliações
- Ordenam e limitam resultados
- Filtram documentos por critérios específicos (exemplo: gênero)

Essas operações tornam as consultas mais completas e a API mais eficiente.

---

## 🚀 Endpoints implementados

### 1. Top 5 Filmes mais Avaliados

- Pipeline que faz um `$lookup` para juntar filmes e avaliações
- Calcula a média das notas (`$avg`)
- Ordena do maior para o menor (`$sort`)
- Limita aos 5 primeiros (`$limit`)
- Retorna nome do filme e média da avaliação

> **URL:** `/filmes/pipeline/top-avaliados`

```python
pipeline = [
    {"$lookup": {...}},
    {"$unwind": "$avaliacoes"},
    {"$group": {...}},
    {"$sort": {"media_avaliacao": -1}},
    {"$limit": 5},
    {"$project": {"_id": 0, "nome": 1, "media_avaliacao": 1}}
]
```

### 2. Filmes por Gênero com Média e Quantidade de Avaliações

- Filtra filmes pelo gênero desejado ($match)
- Junta avaliações com $lookup
- Calcula média e quantidade de avaliações por filme ($group)
- Ordena por média de avaliação
- Retorna informações relevantes
- URL: /filmes/pipeline/por-genero?genero=acao


```python
pipeline = [
    {"$match": {"genero": genero}},
    {"$lookup": {...}},
    {"$unwind": {"path": "$avaliacoes", "preserveNullAndEmptyArrays": True}},
    {"$group": {...}},
    {"$sort": {"media_avaliacao": -1}},
    {"$project": {"_id": 0, "nome": 1, "media_avaliacao": 1, "quantidade_avaliacoes": 1}}
]
```


![busca por nome utilizando index](./image/print.png)

![busca por nome utilizando index](./image/print2.png)