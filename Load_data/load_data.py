

import pandas as pd
import psycopg2

# Load CSV
df = pd.read_csv("/mnt/h/Scraping/ntc_chatbot_v3.csv")

df = df.fillna("")
df["combined"] = df["question"] + " " + df["answer"] + " " + df["raw_text"]

# Connect DB
conn = psycopg2.connect(
    dbname="rag_db",
    user="postgres",
    password="1234",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO documents 
        (url, page_title, section, content_type, question, answer, raw_text, links_on_page)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        row["url"], row["page_title"], row["section"], row["content_type"],
        row["question"], row["answer"], row["raw_text"], row["links_on_page"]
    ))

conn.commit()
cur.close()
conn.close()
