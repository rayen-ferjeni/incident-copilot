from pathlib import Path

import psycopg
from langchain_ollama import OllamaEmbeddings

DB = "postgresql://postgres:devpassword@localhost:5433/copilot"
KNOWLEDGE = Path(__file__).resolve().parent.parent / "knowledge"
embeddings = OllamaEmbeddings(model="nomic-embed-text")


def main():
    files = sorted(KNOWLEDGE.glob("*.md"))
    texts = [f.read_text(encoding="utf-8-sig") for f in files]
    vectors = embeddings.embed_documents([f"search_document: {t}" for t in texts])

    with psycopg.connect(DB) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.execute("""CREATE TABLE IF NOT EXISTS runbooks (
            name text PRIMARY KEY, content text NOT NULL, embedding vector(768) NOT NULL)""")
        for file, text, vector in zip(files, texts, vectors):
            conn.execute(
                """INSERT INTO runbooks VALUES (%s, %s, %s::vector)
                   ON CONFLICT (name) DO UPDATE
                   SET content = EXCLUDED.content, embedding = EXCLUDED.embedding""",
                (file.stem, text, str(vector)),
            )
    print(f"{len(files)} runbooks indexés")


if __name__ == "__main__":
    main()
