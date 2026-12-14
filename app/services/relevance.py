
import os
import logging
import numpy as np

from dotenv import load_dotenv
from google import genai
from functools import lru_cache

load_dotenv()

logger = logging.getLogger(__name__)


@lru_cache(maxsize=256)
def get_embedding(text: str):
    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )

    return np.array(
        response.embeddings[0].values
    )


def cosine_similarity(vector1, vector2):
    denominator = (
        np.linalg.norm(vector1)
        * np.linalg.norm(vector2)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(vector1, vector2) / denominator
    )


def calculate_relevance(
    post_content: str,
    agent_interests: list[str]
) -> int:

    if not post_content or not agent_interests:
        return 0

    try:
        post_embedding = get_embedding(post_content)

        scores = []

        for interest in agent_interests:
            interest_embedding = get_embedding(interest)

            similarity = cosine_similarity(
                post_embedding,
                interest_embedding
            )

            scores.append(similarity)

        score = max(scores, default=0)

        return max(0, min(100, round(score * 100)))

    except Exception:
        logger.exception("Semantic matching failed")

        # Keyword fallback if Gemini is unavailable
        matches = sum(
            1 for interest in agent_interests
            if interest.lower() in post_content.lower()
        )

        return round(
            matches / len(agent_interests) * 100
        )
