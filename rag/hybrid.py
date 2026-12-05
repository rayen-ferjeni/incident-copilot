import psycopg

from ingest import DB
from query import search


def keyword_search(question: str, k: int = 10):
    sql = """
        WITH q AS (
            SELECT replace(plainto_tsquery('french', %s)::text, '&', '|')::tsquery AS query
        )
        SELECT name FROM runbooks, q
        WHERE to_tsvector('french', content) @@ query
        ORDER BY ts_rank(to_tsvector('french', content), query) DESC
        LIMIT %s"""
    with psycopg.connect(DB) as conn:
        return [row[0] for row in conn.execute(sql, (question, k))]


def hybrid_search(question: str, k: int = 3):
    vector_names = [name for name, _ in search(question, 10)]
    scores = {}
    for ranking in (vector_names, keyword_search(question)):
        for position, name in enumerate(ranking, 1):
            scores[name] = scores.get(name, 0) + 1 / (60 + position)
    return sorted(scores, key=scores.get, reverse=True)[:k]