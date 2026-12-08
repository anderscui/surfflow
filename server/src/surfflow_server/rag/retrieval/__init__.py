# coding=utf-8
from surfflow_server.schemas.rag import SearchHit


def parse_search_hits(response: dict) -> list[SearchHit]:
    results = []

    for hit in response['hits']['hits']:
        source = hit['_source']

        results.append(
            SearchHit(
                chunk_id=source['chunk_id'],
                article_id=source['article_id'],
                document_id=source['document_id'],
                article_title=source['title'],
                text=source['text'],
                score=hit['_score'],
                collection=source.get('collection'),
                published_at=source.get('published_at'),
            )
        )

    return results
