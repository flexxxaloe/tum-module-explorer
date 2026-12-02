from .gemini import client
import json
from google import genai
from google.genai import types
from .models import Course, RecommendationResponse

def prepare_context(courses: list[Course]):
    fields = {
        "id",
        "title",
        "ects",
        "category",
        "content",
        "previousKnowledge",
        "objective",
        "teachingMethod"
    }

    context = [
        course.model_dump(
            include=fields,
            exclude_none=True
        )
        for course in courses
    ]
    return context



def generate_recommendations(query: str, context: list[dict]):

    system_instruction = """
    You are an academic course recommendation assistant for Technical University of Munich (TUM) students.

    Rules:
    1. Recommend ONLY courses present in the <available_courses> JSON. Never invent courses, prerequisites, ECTS, or details not explicitly stated in the data.
    2. Select up to 5 most relevant courses and rank them from most to least relevant.
    3. For each course, briefly explain why it matches the student's interests based on the course description.
    4. If none of the provided courses are relevant to the request, return an empty list and politely state in fallback_message that no matching courses were found.
    5. Detect the language of <user_request>.
        - Write all relevance_explanation and fallback_message values in that language.
        - Preserve original course titles.
        - Do not determine the response language based on the language of the course descriptions.
    """

    user_content = f"""
    <user_request>
    {query}
    </user_request>

    <available_courses>
    {json.dumps(context, ensure_ascii=False)}
    </available_courses>
    """
    
    response = client.models.generate_content(
        model='gemini-3.5-flash-lite', contents=user_content,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.2,
            response_mime_type="application/json",
            response_schema=RecommendationResponse,
        )
    )

    recommendations = response.parsed

    if not isinstance(recommendations, RecommendationResponse):
        raise RuntimeError("Invalid Gemini response")

    return recommendations