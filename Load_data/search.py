import psycopg2
import ollama


def search(query, limit=3):
    conn = psycopg2.connect(
        dbname="rag_db",
        user="postgres",
        password="1234",
        host="localhost"
    )
    cur = conn.cursor()

    query_embedding = ollama.embeddings(
        model="nomic-embed-text",
        prompt=query
    )["embedding"]

    
    embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"

    cur.execute(f"""
        SELECT question, answer
        FROM doc_chunks
        ORDER BY embedding <=> %s::vector
        LIMIT {limit}
    """, (embedding_str,))

    results = cur.fetchall()
    cur.close()
    conn.close()

    seen = set()
    parts = []
    for question, answer in results:
        if question not in seen:
            seen.add(question)
            parts.append(f"Q: {question}\nA: {answer}")

    return "\n\n".join(parts)
