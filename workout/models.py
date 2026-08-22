from dataclasses import dataclass
from typing import Literal

FitnessGoal = Literal["Build muscle", "Lose fat", "General fitness", "Improve endurance"]
ExperienceLevel = Literal["Beginner", "Intermediate", "Advanced"]
Equipment = Literal["No equipment", "Home dumbbells", "Full gym"]

MIN_DAYS = 1
MAX_DAYS = 7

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


@dataclass(frozen=True)
class WorkoutInputs:
    fitness_goal: FitnessGoal
    experience_level: ExperienceLevel
    days_per_week: int
    equipment: Equipment
    injuries: str | None = None

    def injuries_label(self) -> str:
        if self.injuries and self.injuries.strip():
            return self.injuries.strip()
        return "None reported"


class PlanGenerationError(Exception):
    """Raised when a workout plan cannot be generated or updated."""
