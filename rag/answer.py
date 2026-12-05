import sys

from langchain_ollama import ChatOllama

from ingest import KNOWLEDGE
from query import search

llm = ChatOllama(model="qwen2.5:3b", temperature=0, num_ctx=4096)


def answer(question: str):
    names = [name for name, _ in search(question)]
    context = "\n\n".join(
        f"[{n}]\n{(KNOWLEDGE / f'{n}.md').read_text(encoding='utf-8-sig')}" for n in names
    )
    prompt = f"""Tu es un assistant DevOps. Réponds en français, uniquement avec les documents.
Cite le document utilisé entre crochets, par exemple [db_stop].
Si plusieurs causes sont possibles, explique comment les distinguer.
Si les documents ne répondent pas à la question, réponds : Je ne sais pas.

DOCUMENTS:
{context}

QUESTION: {question}"""
    return llm.invoke(prompt).content, names


if __name__ == "__main__":
    text, sources = answer(" ".join(sys.argv[1:]) or "nginx répond 502")
    print(text)
    print("\nRunbooks consultés :", ", ".join(sources))