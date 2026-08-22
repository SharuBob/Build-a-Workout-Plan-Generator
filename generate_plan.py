import os
import re
import unicodedata
from typing import Literal

from dotenv import load_dotenv
from groq import Groq, GroqError

load_dotenv()

FitnessGoal = Literal["Build muscle", "Lose fat", "General fitness", "Improve endurance"]
ExperienceLevel = Literal["Beginner", "Intermediate", "Advanced"]
Equipment = Literal["No equipment", "Home dumbbells", "Full gym"]

MIN_DAYS = 1
MAX_DAYS = 7

SYSTEM_PROMPT = """You are a practical fitness coach writing weekly workout plans a real person can follow.

Hard constraints — never ignore these:
- Use only the number of training days given. Label them Day 1 through Day N. Do not add extra days.
- Use only equipment the person has:
  - No equipment: bodyweight only. No dumbbells, machines, cables, or barbells.
  - Home dumbbells: bodyweight plus dumbbells. No machines, cables, or barbells.
  - Full gym: free weights, machines, and cables are allowed.
- Injuries and limitations override everything else. Do not prescribe movements that aggravate them. Substitute safer alternatives and note the substitution briefly.
- Match volume and complexity to experience:
  - Beginner: simple compound patterns, moderate volume, extra rest, clear form cues.
  - Intermediate: balanced volume, some accessory work.
  - Advanced: higher volume or intensity, but still realistic for the days available.

Output format (markdown only, no preamble before Day 1 unless an injury disclaimer is required):
- If injuries or limitations are provided, start with a short disclaimer: this is not medical advice; a clinician should clear exercise after injury.
- Then a one-line weekly overview (goal + split).
- For each day, use ASCII headings exactly like "## Day 1 — session name" (regular spaces, not special unicode spaces):
  - Warm-up (3–5 minutes, specific)
  - Main work as a markdown table or bullet list with Exercise | Sets | Reps | Rest
  - Cool-down (brief)
- End with 3–5 practical notes (progression, rest days, when to skip a session).

Stay in scope:
- No medical claims, diagnoses, or supplement prescriptions.
- No "do some squats" vagueness — every exercise needs sets and reps.
- Keep the plan usable in a single week. Do not write a month-long program.
"""


class PlanGenerationError(Exception):
    """Raised when a workout plan cannot be generated."""


def _looks_like_weekly_plan(text: str) -> bool:
    normalized = unicodedata.normalize("NFKC", text)
    return re.search(r"Day\s*1", normalized, re.IGNORECASE) is not None


def _user_prompt(
    fitness_goal: FitnessGoal,
    experience_level: ExperienceLevel,
    days_per_week: int,
    equipment: Equipment,
    injuries: str | None,
) -> str:
    injuries_text = injuries.strip() if injuries and injuries.strip() else "None reported"
    return (
        "Write a one-week workout plan for this person.\n\n"
        f"- Fitness goal: {fitness_goal}\n"
        f"- Experience level: {experience_level}\n"
        f"- Days available per week: {days_per_week}\n"
        f"- Equipment: {equipment}\n"
        f"- Injuries or limitations: {injuries_text}\n"
    )


def generate_workout_plan(
    fitness_goal: FitnessGoal,
    experience_level: ExperienceLevel,
    days_per_week: int,
    equipment: Equipment,
    injuries: str | None = None,
) -> str:
    if not isinstance(days_per_week, int) or not (MIN_DAYS <= days_per_week <= MAX_DAYS):
        raise PlanGenerationError("Please choose between 1 and 7 days.")

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise PlanGenerationError("API key not configured. Add GROQ_API_KEY to your .env file.")

    client = Groq(api_key=api_key)
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    user_content = _user_prompt(
        fitness_goal,
        experience_level,
        days_per_week,
        equipment,
        injuries,
    )

    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            temperature=0.6,
            max_tokens=2500,
        )
    except GroqError:
        raise PlanGenerationError("Could not generate a plan right now. Try again.") from None
    except Exception:
        raise PlanGenerationError("Could not generate a plan right now. Try again.") from None

    plan = completion.choices[0].message.content
    if not plan or not plan.strip():
        raise PlanGenerationError("The model returned an empty plan. Try again.")

    stripped = unicodedata.normalize("NFKC", plan.strip())
    if not _looks_like_weekly_plan(stripped):
        raise PlanGenerationError("The model returned an empty plan. Try again.")

    return stripped
