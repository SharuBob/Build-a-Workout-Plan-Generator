from dotenv import load_dotenv

from workout.llm import complete_chat, looks_like_weekly_plan
from workout.models import MAX_DAYS, MIN_DAYS, PlanGenerationError, WorkoutInputs
from workout.prompts import (
    SYSTEM_PROMPT,
    generate_user_prompt,
    regenerate_user_prompt,
    swap_user_prompt,
)

load_dotenv()


def generate_workout_plan(inputs: WorkoutInputs) -> str:
    _validate_inputs(inputs)
    return _request_plan(generate_user_prompt(inputs), temperature=0.6)


def regenerate_workout_plan(inputs: WorkoutInputs, previous_plan: str) -> str:
    _validate_inputs(inputs)
    if not previous_plan.strip():
        raise PlanGenerationError("Generate a plan first, then regenerate a variation.")
    return _request_plan(regenerate_user_prompt(inputs, previous_plan), temperature=0.9)


def swap_exercise(inputs: WorkoutInputs, current_plan: str, exercise: str) -> str:
    _validate_inputs(inputs)
    target = exercise.strip()
    if not target:
        raise PlanGenerationError("Choose an exercise to swap.")
    if not current_plan.strip():
        raise PlanGenerationError("Generate a plan first, then swap an exercise.")
    return _request_plan(swap_user_prompt(inputs, current_plan, target), temperature=0.7)


def _validate_inputs(inputs: WorkoutInputs) -> None:
    if not isinstance(inputs.days_per_week, int) or not (MIN_DAYS <= inputs.days_per_week <= MAX_DAYS):
        raise PlanGenerationError("Please choose between 1 and 7 days.")


def _request_plan(user_content: str, *, temperature: float) -> str:
    plan = complete_chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=temperature,
    )
    if not looks_like_weekly_plan(plan):
        raise PlanGenerationError("The model returned an empty plan. Try again.")
    return plan
