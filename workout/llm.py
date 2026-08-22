import os
import re
import unicodedata

from groq import Groq, GroqError

from workout.models import PlanGenerationError

DEFAULT_MODEL = "openai/gpt-oss-20b"


def complete_chat(
    messages: list[dict[str, str]],
    *,
    temperature: float,
    max_tokens: int = 2500,
) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise PlanGenerationError("API key not configured. Add GROQ_API_KEY to your .env file.")

    client = Groq(api_key=api_key)
    model = os.getenv("GROQ_MODEL", DEFAULT_MODEL)

    try:
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except GroqError:
        raise PlanGenerationError("Could not generate a plan right now. Try again.") from None
    except Exception:
        raise PlanGenerationError("Could not generate a plan right now. Try again.") from None

    content = completion.choices[0].message.content
    if not content or not content.strip():
        raise PlanGenerationError("The model returned an empty plan. Try again.")

    return unicodedata.normalize("NFKC", content.strip())


def looks_like_weekly_plan(text: str) -> bool:
    return re.search(r"Day\s*1", text, re.IGNORECASE) is not None
