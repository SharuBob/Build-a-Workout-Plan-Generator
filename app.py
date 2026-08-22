import streamlit as st

from workout import (
    EQUIPMENT_OPTIONS,
    EXPERIENCE_LEVELS,
    FITNESS_GOALS,
    MAX_DAYS,
    MIN_DAYS,
    Equipment,
    ExperienceLevel,
    FitnessGoal,
    PlanGenerationError,
    WorkoutInputs,
    extract_exercise_names,
    generate_workout_plan,
    regenerate_workout_plan,
    swap_exercise,
)

PLAN_KEY = "plan"
INPUTS_KEY = "inputs"


def _init_session() -> None:
    st.session_state.setdefault(PLAN_KEY, None)
    st.session_state.setdefault(INPUTS_KEY, None)


def _collect_inputs() -> WorkoutInputs:
    fitness_goal: FitnessGoal = st.selectbox("Fitness goal", FITNESS_GOALS)
    experience_level: ExperienceLevel = st.selectbox("Experience level", EXPERIENCE_LEVELS)
    days_per_week: int = st.slider(
        "Days available per week",
        min_value=MIN_DAYS,
        max_value=MAX_DAYS,
        value=3,
    )
    equipment: Equipment = st.selectbox("Equipment access", EQUIPMENT_OPTIONS)
    injuries_raw: str = st.text_area(
        "Injuries or limitations (optional)",
        placeholder='e.g. "bad knees", "no overhead pressing"',
        height=80,
    )
    return WorkoutInputs(
        fitness_goal=fitness_goal,
        experience_level=experience_level,
        days_per_week=days_per_week,
        equipment=equipment,
        injuries=injuries_raw.strip() or None,
    )


def _save_plan(plan: str, inputs: WorkoutInputs) -> None:
    st.session_state[PLAN_KEY] = plan
    st.session_state[INPUTS_KEY] = inputs


def _try_update_plan(label: str, factory, inputs: WorkoutInputs) -> bool:
    with st.spinner(label):
        try:
            plan = factory()
        except PlanGenerationError as exc:
            st.error(str(exc))
            return False
        _save_plan(plan, inputs)
        return True


st.set_page_config(page_title="Workout Plan Generator", layout="centered")
_init_session()

st.title("Workout Plan Generator")
st.caption("Tell the coach about you. Get a week you can actually follow.")

with st.sidebar:
    st.header("About you")
    inputs = _collect_inputs()

current_plan: str | None = st.session_state[PLAN_KEY]
generate_col, regenerate_col = st.columns(2)
with generate_col:
    generate_clicked = st.button("Generate Plan", type="primary")
with regenerate_col:
    regenerate_clicked = st.button("Regenerate", disabled=not current_plan)

if generate_clicked:
    if inputs.days_per_week < MIN_DAYS or inputs.days_per_week > MAX_DAYS:
        st.error("Please choose between 1 and 7 days.")
    elif _try_update_plan("Writing your weekly plan...", lambda: generate_workout_plan(inputs), inputs):
        st.rerun()
elif regenerate_clicked and current_plan:
    if _try_update_plan(
        "Writing a different variation...",
        lambda: regenerate_workout_plan(inputs, current_plan),
        inputs,
    ):
        st.rerun()

plan: str | None = st.session_state[PLAN_KEY]
if not plan:
    st.info("Fill in the sidebar, then click **Generate Plan**.")
    st.stop()

st.markdown(plan)

download_md, download_txt = st.columns(2)
with download_md:
    st.download_button(
        "Download .md",
        data=plan,
        file_name="workout_plan.md",
        mime="text/markdown",
    )
with download_txt:
    st.download_button(
        "Download .txt",
        data=plan,
        file_name="workout_plan.txt",
        mime="text/plain",
    )

exercises = extract_exercise_names(plan)
if exercises:
    with st.expander("Swap this exercise"):
        selected = st.selectbox("Exercise to replace", exercises)
        if st.button("Swap this exercise"):
            stored_inputs: WorkoutInputs = st.session_state[INPUTS_KEY] or inputs
            if _try_update_plan(
                f'Swapping "{selected}"...',
                lambda: swap_exercise(stored_inputs, plan, selected),
                stored_inputs,
            ):
                st.rerun()
