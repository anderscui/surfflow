# coding=utf-8
from collections.abc import Callable

from elasticsearch import Elasticsearch

from surfflow_server.config import ES_INDEX_SURFFLOW_DOC, ES_SERVER
from surfflow_server.rag.embedding import embed_texts
from surfflow_server.rag.retrieval import parse_search_hits
from surfflow_server.schemas.rag import SearchHit


def search_dense(
    es: Elasticsearch,
    query: str,
    top_k: int = 20,
    collection: str | None = None,
    year_start: int | None = None,
    year_end: int | None = None,
    index_name: str = ES_INDEX_SURFFLOW_DOC,
    vector_field: str = 'embedding_06b',
    embed_fn: Callable[[list[str]], list[list[float]]] = embed_texts,
    num_candidates: int = 100,
) -> list[SearchHit]:
    if not query.strip() or top_k <= 0:
        return []

    query_vector = embed_fn([query])[0]

    filters = []

    if collection is not None:
        filters.append({'term': {'collection': collection}})

    if year_start is not None or year_end is not None:
        year_range = {}

        if year_start is not None:
            year_range['gte'] = year_start
        if year_end is not None:
            year_range['lte'] = year_end

        filters.append({'range': {'published_year': year_range}})

    knn = {
        'field': vector_field,
        'query_vector': query_vector,
        'k': top_k,
        'num_candidates': max(top_k, num_candidates),
    }

    if filters:
        knn['filter'] = filters

    response = es.search(
        index=index_name,
        knn=knn,
        size=top_k,
        source_excludes=[
            'embedding',
            'embedding_06b',
            'embedding_gamma_740m',
        ],
    )

    return parse_search_hits(response)


if __name__ == '__main__':
    es = Elasticsearch(ES_SERVER)
    # query = 'Ukraine Russia Trump'
    # query = 'Trump Zelensky Putin'
    query = 'America’s Treasury Department transferred $20bn to a fund at the World Bank that Ukraine can use for non-military spending.'

    hits = search_dense(
        es,
        query,
        top_k=10,
    )

    found_docs = set()
    for rank, hit in enumerate(hits, 1):
        if hit.document_id in found_docs:
            continue
        found_docs.add(hit.document_id)

        print(f'{rank}. {hit.article_title}')
        print(f'   Score: {hit.score:.3f}')
        print(f'   Collection: {hit.collection}, {hit.published_at}')
        print(f'   {hit.text[:500]}')
        print('-' * 60)
