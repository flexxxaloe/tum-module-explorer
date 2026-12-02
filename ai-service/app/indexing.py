from .database import save_embedding, get_unindexed_courses
from .embeddings import generate_embeddings
from .models import UsedData, Course

def index_course(course: Course):
    essential_data = course.model_dump(
        include=set(UsedData.model_fields),
        exclude_none=True
    )
    
    text = "\n".join(f"{key}: {value}" for key, value in essential_data.items() if value.strip())

    embeddings = generate_embeddings(text, "RETRIEVAL_DOCUMENT")

    save_embedding(course.id, embeddings, "gemini-embedding-001")

def index_courses():
    courses = get_unindexed_courses()
    total = len(courses)

    for i, row in enumerate(courses, start=1):
        course = Course.model_validate(row)
        index_course(course)

        print(f"[{i}/{total}] Indexed: {course.title}")