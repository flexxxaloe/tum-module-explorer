from fastapi import FastAPI, HTTPException, Header, Depends
from time import perf_counter

from .embeddings import generate_embeddings
from .database import get_database_connection
from .indexing import index_course
from .models import Course, SearchRequest
from .database import find_similar_courses
from .generation import prepare_context, generate_recommendations
from .enrichment import enrich_recommendations
from .indexing import index_courses

import os
import secrets


app = FastAPI()

def verify_admin_secret(x_api_key: str | None = Header(default=None)):
    admin_secret = os.getenv("ADMIN_SECRET")
    if not admin_secret:
        raise HTTPException(
            status_code=503,
            detail="Admin access not configured"
        )
    
    if not x_api_key or not secrets.compare_digest(x_api_key, admin_secret):
        raise HTTPException(
            status_code=401,
            detail="Invalid api key"
        )

@app.post("/index-all", dependencies=[Depends(verify_admin_secret)])
def index_all():
    index_courses()
    return {"status": "success"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/db-test")
def db_test():
    try:
        with get_database_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM courses")
                result = cur.fetchone()

        return {"courses_count": result[0]}
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database connection failed: {str(e)}"
        )



@app.post("/index")
def index(course: Course):
    
    index_course(course)

    return {"status": "success"}




@app.post("/search")
def search(request: SearchRequest):
    
    text = request.query.strip()

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Searched information cannot be empty"
        )
    
    start = perf_counter()
    embeddings = generate_embeddings(text, "RETRIEVAL_QUERY")
    print(f"Embeddings: {perf_counter() - start:.2f}s")

    start = perf_counter()
    courses = find_similar_courses(embeddings, 20)
    context = prepare_context(courses)
    print(f"Retrieval: {perf_counter() - start:.2f}s")

    start = perf_counter()
    recommendations = generate_recommendations(text, context)
    print(f"Generation: {perf_counter() - start:.2f}s")

    start = perf_counter()
    result = enrich_recommendations(recommendations, courses)
    print(f"Enrichment: {perf_counter() - start:.2f}s")

    return result

    