import json
import os
import pg8000.dbapi

def get_connection():
    return pg8000.dbapi.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        database="ai_documents",
        user="aiuser",
        password=os.environ["POSTGRES_PASSWORD"]
    )
    
def save_chunks(document_id, chunks):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        for chunk in chunks:
            cursor.execute(
                """
                INSERT INTO document_chunks (
                    document_id,
                    chunk_id,
                    page_number,
                    content,
                    embedding
                )
                VALUES (%s::uuid, %s, %s, %s, %s::vector)
                ON CONFLICT (document_id, chunk_id)
                DO UPDATE SET
                    page_number = EXCLUDED.page_number,
                    content = EXCLUDED.content,
                    embedding = EXCLUDED.embedding
                """,
                (
                    str(document_id),
                    chunk["chunk_id"],
                    chunk["page_number"],
                    chunk["text"],
                    json.dumps(chunk["embedding"])
                )
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
    
    
def search_chunks(document_id, query_vector, limit=3):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                chunk_id,
                page_number,
                content,
                embedding <=> %s::vector AS distance
            FROM document_chunks
            WHERE document_id = %s::uuid
            ORDER BY distance
            LIMIT %s
            """,
            (
                json.dumps(query_vector),
                str(document_id),
                limit
            )
        )

        rows = cursor.fetchall()

        results = []

        for row in rows:
            results.append({
                "chunk_id": row[0],
                "page_number": row[1],
                "text": row[2],
                "similarity": round(1 - row[3], 4)
            })

        return results

    finally:
        conn.close()
        
  
def save_conversation(document_id, question, answer, sources):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO conversation_history (
                document_id,
                question,
                answer,
                sources
            )
            VALUES (%s::uuid, %s, %s, %s::jsonb)
            """,
            (
                str(document_id),
                question,
                answer,
                json.dumps(sources)
            )
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
        
def get_history(document_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, question, answer, created_at
            FROM conversation_history
            WHERE document_id = %s::uuid
            ORDER BY created_at DESC, id DESC
            LIMIT 20
            """,
            (str(document_id),)
        )

        rows = cursor.fetchall()

        return [
            {
                "id": row[0],
                "question": row[1],
                "answer": row[2],
                "created_at": row[3]
            }
            for row in reversed(rows)
        ]

    finally:
        conn.close()