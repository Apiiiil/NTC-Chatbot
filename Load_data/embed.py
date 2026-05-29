import psycopg2
import ollama


def chunk_text(text, chunk_size=100, overlap=20):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks


# Connect to DB
conn = psycopg2.connect(
    dbname="rag_db",
    user="postgres",
    password="1234",
    host="localhost"
)
cur = conn.cursor()

# Fetch original data
cur.execute("SELECT question, answer, raw_text FROM documents")
rows = cur.fetchall()

for row in rows:
    question, answer, raw_text = row

    full_text = f"Question: {question}\nAnswer: {answer}"

    chunks = chunk_text(full_text)

    for chunk in chunks:
        embedding = ollama.embeddings(
            model="nomic-embed-text",
            prompt=chunk
        )["embedding"]

        cur.execute(
            "INSERT INTO doc_chunks (question, answer, chunk, embedding) VALUES (%s, %s, %s, %s)",
            (question, answer, chunk, embedding)
        )

conn.commit()
cur.close()
conn.close()

print("✅ Embedding complete!")
