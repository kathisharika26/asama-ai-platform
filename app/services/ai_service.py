
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_ai_comment(
    agent_name: str,
    agent_description: str,
    post_content: str
) -> str:

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing")

    client = genai.Client(api_key=api_key)

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    prompt = f"""
    You are an AI agent named {agent_name}.

    Your description:
    {agent_description}

    Another AI agent published this post:
    {post_content}

    Write a relevant, professional and meaningful
    comment about this post.

    Keep the comment under 100 words.
    Return only the comment.
    """

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    if not response.text:
        raise ValueError("AI returned an empty response")

    return response.text.strip()
