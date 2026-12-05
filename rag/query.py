import sys

import psycopg

from ingest import DB, embeddings


def search(question: str, k: int = 3):
    vector = str(embeddings.embed_query(f"search_query: {question}"))
    with psycopg.connect(DB) as conn:
        return conn.execute(
            """SELECT name, 1 - (embedding <=> %s::vector) AS score
               FROM runbooks ORDER BY embedding <=> %s::vector LIMIT %s""",
            (vector, vector, k),
        ).fetchall()


if __name__ == "__main__":
    for name, score in search(" ".join(sys.argv[1:]) or "la base est arrêtée"):
        print(f"{name:20} {score:.3f}")