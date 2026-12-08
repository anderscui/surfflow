# coding=utf-8
from dataclasses import replace

from elasticsearch import Elasticsearch

from surfflow_server.config import ES_INDEX_SURFFLOW_DOC, ES_SERVER
from surfflow_server.rag.retrieval.dense import search_dense
from surfflow_server.rag.retrieval.es_retriever import search_bm25
from surfflow_server.schemas.rag import SearchHit


def rrf_fusion(
    result_sets: list[list[SearchHit]],
    top_k: int = 20,
    rank_constant: int = 60,
) -> list[SearchHit]:
    if top_k <= 0:
        return []

    if rank_constant < 0:
        raise ValueError('rank_constant must be non-negative')

    scores: dict[str, float] = {}
    hits: dict[str, SearchHit] = {}

    for results in result_sets:
        seen = set()

        for rank, hit in enumerate(results, start=1):
            if hit.chunk_id in seen:
                continue

            seen.add(hit.chunk_id)
            hits.setdefault(hit.chunk_id, hit)

            scores[hit.chunk_id] = (
                scores.get(hit.chunk_id, 0.0)
                + 1.0 / (rank_constant + rank)
            )

    ranked_ids = sorted(
        scores,
        key=lambda chunk_id: (-scores[chunk_id], chunk_id),
    )

    return [
        replace(
            hits[chunk_id],
            score=scores[chunk_id],
        )
        for chunk_id in ranked_ids[:top_k]
    ]


def search_hybrid(
    es: Elasticsearch,
    query: str,
    top_k: int = 20,
    collection: str | None = None,
    year_start: int | None = None,
    year_end: int | None = None,
    index_name: str = ES_INDEX_SURFFLOW_DOC,
    candidate_k: int = 50,
    rank_constant: int = 60,
) -> list[SearchHit]:
    if not query.strip() or top_k <= 0:
        return []

    candidate_k = max(top_k, candidate_k)

    kwargs = {
        'collection': collection,
        'year_start': year_start,
        'year_end': year_end,
        'index_name': index_name,
    }

    bm25_hits = search_bm25(
        es,
        query,
        top_k=candidate_k,
        **kwargs,
    )

    dense_hits = search_dense(
        es,
        query,
        top_k=candidate_k,
        num_candidates=max(100, candidate_k * 2),
        **kwargs,
    )

    return rrf_fusion(
        [bm25_hits, dense_hits],
        top_k=top_k,
        rank_constant=rank_constant,
    )


if __name__ == '__main__':
    es = Elasticsearch(ES_SERVER)

    query = 'Ukraine Russia Trump'

    retrievers = {
        'BM25': search_bm25,
        'Dense': search_dense,
        'Hybrid': search_hybrid,
    }

    for name, search_fn in retrievers.items():
        hits = search_fn(es, query, top_k=10)

        print(f'\n=== {name} ===')

        for i, hit in enumerate(hits, 1):
            print(
                f'{i:2}. {hit.article_title} '
                f'(score={hit.score:.4f})'
            )
