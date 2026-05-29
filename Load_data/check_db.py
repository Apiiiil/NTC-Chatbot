"""
check_db.py — Run this in WSL to verify your database is correct.

Usage:
    python check_db.py

This checks:
  1. Whether eSIM and VoWiFi rows exist in doc_chunks
  2. Whether search returns them correctly for relevant queries
  3. Whether the vector format is correct
"""

import psycopg2
import ollama

CONN = dict(dbname="rag_db", user="postgres", password="1234", host="localhost")

def to_vec_str(vec):
    return "[" + ",".join(map(str, vec)) + "]"

def main():
    conn = psycopg2.connect(**CONN)
    cur = conn.cursor()

    # ── 1. Count total rows ───────────────────────────────
    cur.execute("SELECT COUNT(*) FROM doc_chunks")
    total = cur.fetchone()[0]
    print(f"Total chunks in doc_chunks: {total}")

    cur.execute("SELECT COUNT(*) FROM documents")
    total_docs = cur.fetchone()[0]
    print(f"Total rows in documents:    {total_docs}")
    print()

    # ── 2. Check eSIM and VoWiFi exist ───────────────────
    for keyword in ["eSIM", "VoWiFi", "recharge", "chairman", "4G"]:
        cur.execute(
            "SELECT COUNT(*) FROM doc_chunks WHERE answer ILIKE %s",
            (f"%{keyword}%",)
        )
        count = cur.fetchone()[0]
        status = "✅" if count > 0 else "❌ MISSING — run patch_db.py"
        print(f"  {status}  '{keyword}' chunks: {count}")

    print()

    # ── 3. Live search test ───────────────────────────────
    test_queries = [
        "What is eSIM and how do I get it?",
        "What is VoWiFi?",
        "How do I recharge my NTC number?",
        "Who is the chairman of Nepal Telecom?",
    ]

    for q in test_queries:
        print(f"QUERY: {q}")
        vec = ollama.embeddings(model="nomic-embed-text", prompt=q)["embedding"]
        vec_str = to_vec_str(vec)
        cur.execute("""
            SELECT question, answer
            FROM doc_chunks
            ORDER BY embedding <=> %s::vector
            LIMIT 1
        """, (vec_str,))
        row = cur.fetchone()
        if row:
            print(f"  TOP MATCH Q: {row[0][:80]}")
            print(f"  TOP MATCH A: {row[1][:120]}...")
        else:
            print("  ❌ No results returned")
        print()

    cur.close()
    conn.close()
    print("Done. If any keyword shows MISSING above, run: python patch_db.py")

if __name__ == "__main__":
    main()
