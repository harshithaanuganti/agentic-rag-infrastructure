import os
import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

from chunk import chunk_documents
from fetch_hn import fetch_corpus

EMBED_MODEL = "all-MiniLM-L6-v2"  # free, local, 384-dim — a standard, well-tested default
EMBED_DIM = 384

DB_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ragdb")

def get_connection():
    conn = psycopg.connect(DB_URL, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    return conn

def ensure_table(conn):
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS chunks (
            id SERIAL PRIMARY KEY,
            doc_id TEXT,
            chunk_index INT,
            title TEXT,
            url TEXT,
            text TEXT,
            embedding VECTOR({EMBED_DIM})
        )
    """)

def embed_and_store(chunks, batch_size=32):
    model = SentenceTransformer(EMBED_MODEL)
    conn = get_connection()
    ensure_table(conn)

    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, batch_size=batch_size, show_progress_bar=True)

    with conn.cursor() as cur:
        for chunk, emb in zip(chunks, embeddings):
            cur.execute(
                "INSERT INTO chunks (doc_id, chunk_index, title, url, text, embedding) VALUES (%s, %s, %s, %s, %s, %s)",
                (str(chunk["doc_id"]), chunk["chunk_index"], chunk["title"], chunk["url"], chunk["text"], emb),
            )
    conn.close()
    print(f"Stored {len(chunks)} chunks with embeddings")

if __name__ == "__main__":
    corpus = fetch_corpus(limit=50, max_comments_per_story=10)
    chunks = chunk_documents(corpus)
    embed_and_store(chunks)