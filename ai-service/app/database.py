import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from pgvector import Vector
from psycopg.rows import dict_row
from .models import Course

load_dotenv()

database_url = os.getenv("DATABASE_URL")

def get_database_connection():
    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    conn = psycopg.connect(database_url)

    register_vector(conn) # teach db to understand vectors; Vector -> we say it's a vector

    return conn

def save_embedding(course_id: int, embedding: list[float], model_name: str):

    with get_database_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO course_embeddings
                    (course_id, embedding, model_name, updated_at) 
                VALUES (%s, %s, %s, NOW())
                ON CONFLICT (course_id)
                DO UPDATE SET
                    embedding = EXCLUDED.embedding,
                    model_name = EXCLUDED.model_name,
                    updated_at = NOW()
                """, 
                (course_id, Vector(embedding), model_name) 
            )


def get_unindexed_courses():
    with get_database_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT c.*
                FROM courses c
                LEFT JOIN course_embeddings e ON c.id = e.course_id
                WHERE e.course_id IS NULL
                ORDER BY c.id
                """
            ) # changes to the content of those already added are not taken into account.
            result = cur.fetchall()
    
    return result

def find_similar_courses(embedding: list[float], limit: int = 5):
    with get_database_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT c.*,
                    e.embedding <=> %s AS distance
                FROM course_embeddings e
                JOIN courses c ON c.id = e.course_id
                ORDER BY distance ASC
                LIMIT %s;
                """,
                (Vector(embedding), limit)
            )
            result = cur.fetchall()
    
       
    return [Course.model_validate(row) for row in result]