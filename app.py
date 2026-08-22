import streamlit as st

from generate_plan import (
    MAX_DAYS,
    MIN_DAYS,
    Equipment,
    ExperienceLevel,
    FitnessGoal,
    PlanGenerationError,
    generate_workout_plan,
)

FITNESS_GOALS: tuple[FitnessGoal, ...] = (
    "Build muscle",
    "Lose fat",
    "General fitness",
    "Improve endurance",
)
EXPERIENCE_LEVELS: tuple[ExperienceLevel, ...] = (
    "Beginner",
    "Intermediate",
    "Advanced",
)
EQUIPMENT_OPTIONS: tuple[Equipment, ...] = (
    "No equipment",
    "Home dumbbells",
    "Full gym",
)

st.set_page_config(page_title="Workout Plan Generator", layout="centered")
st.title("Workout Plan Generator")
st.caption("Tell the coach about you. Get a week you can actually follow.")

with st.sidebar:
    st.header("About you")
    fitness_goal: FitnessGoal = st.selectbox("Fitness goal", FITNESS_GOALS)
    experience_level: ExperienceLevel = st.selectbox("Experience level", EXPERIENCE_LEVELS)
    days_per_week: int = st.slider("Days available per week", min_value=MIN_DAYS, max_value=MAX_DAYS, value=3)
    equipment: Equipment = st.selectbox("Equipment access", EQUIPMENT_OPTIONS)
    injuries: str = st.text_area(
        "Injuries or limitations (optional)",
        placeholder='e.g. "bad knees", "no overhead pressing"',
        height=80,
    )

generate = st.button("Generate Plan", type="primary")

if generate:
    if days_per_week < MIN_DAYS or days_per_week > MAX_DAYS:
        st.error("Please choose between 1 and 7 days.")
    else:
        with st.spinner("Writing your weekly plan..."):
            try:
                plan = generate_workout_plan(
                    fitness_goal=fitness_goal,
                    experience_level=experience_level,
                    days_per_week=days_per_week,
                    equipment=equipment,
                    injuries=injuries or None,
                )
            except PlanGenerationError as exc:
                st.error(str(exc))
            else:
                st.markdown(plan)
else:
    st.info("Fill in the sidebar, then click **Generate Plan**.")
