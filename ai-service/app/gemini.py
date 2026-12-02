from google import genai
from dotenv import load_dotenv
from google.genai import types

load_dotenv()

client = genai.Client(
    http_options=types.HttpOptions(
        timeout=30_000
    )
)