# coding=utf-8
from dataclasses import dataclass


@dataclass
class SearchHit:
    chunk_id: str
    article_id: str
    document_id: str
    article_title: str
    text: str
    score: float
    collection: str | None = None
    published_at: str | None = None
