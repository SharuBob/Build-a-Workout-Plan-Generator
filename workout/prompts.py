from workout.models import WorkoutInputs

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
  - Main work as a markdown table with columns Exercise | Sets | Reps | Rest
  - Cool-down (brief)
- End with 3–5 practical notes (progression, rest days, when to skip a session).

Stay in scope:
- No medical claims, diagnoses, or supplement prescriptions.
- No "do some squats" vagueness — every exercise needs sets and reps.
- Keep the plan usable in a single week. Do not write a month-long program.
"""


def _profile_block(inputs: WorkoutInputs) -> str:
    return (
        f"- Fitness goal: {inputs.fitness_goal}\n"
        f"- Experience level: {inputs.experience_level}\n"
        f"- Days available per week: {inputs.days_per_week}\n"
        f"- Equipment: {inputs.equipment}\n"
        f"- Injuries or limitations: {inputs.injuries_label()}\n"
    )


def generate_user_prompt(inputs: WorkoutInputs) -> str:
    return "Write a one-week workout plan for this person.\n\n" + _profile_block(inputs)


def regenerate_user_prompt(inputs: WorkoutInputs, previous_plan: str) -> str:
    return (
        "Write a different variation of a one-week workout plan for this person.\n"
        "Keep the same days/week, equipment, and injury constraints.\n"
        "Change the exercise selection and/or split so it is clearly not a copy of the previous plan.\n"
        "Use the same markdown structure.\n\n"
        f"{_profile_block(inputs)}\n"
        "Previous plan (do not copy it):\n"
        f"{previous_plan}\n"
    )


def swap_user_prompt(inputs: WorkoutInputs, current_plan: str, exercise: str) -> str:
    return (
        f'Replace ONLY this exercise: "{exercise}"\n'
        "Use a different exercise that trains a similar movement pattern.\n"
        "Keep sets, reps, and rest in the same ballpark.\n"
        "Do not change any other exercise, day order, or overall structure.\n"
        "Return the full updated weekly plan in the same markdown format.\n\n"
        f"{_profile_block(inputs)}\n"
        "Current plan:\n"
        f"{current_plan}\n"
    )
