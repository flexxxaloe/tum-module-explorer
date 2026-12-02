from google.genai import types
from .gemini import client


def generate_embeddings(text: str, task_type: str) -> list[float]:
    #RETRIEVAL_DOCUMENT и RETRIEVAL_QUERY (task_type) are the two types of embeddings that can be generated.
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=768
        )
    )
    return response.embeddings[0].values
