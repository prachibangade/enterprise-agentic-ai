import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# Demo login: token -> employee_id. A real system would use SSO or JWT.
DEMO_TOKENS = {f"demo-token-{i}": i for i in (101, 102, 103, 104, 105)}


def get_llm():
    from langchain_groq import ChatGroq

    if not os.getenv("GROQ_API_KEY"):
        raise ValueError("GROQ_API_KEY is missing from .env")
    # Small limits keep us inside the free tier.
    return ChatGroq(model=GROQ_MODEL, temperature=0, max_tokens=1024,
                    reasoning_effort="low", max_retries=3, timeout=60)
