import re

_SEPARATOR = re.compile(r"^:?-{3,}:?$")
_HAS_DIGIT = re.compile(r"\d")
_SKIP_NAMES = {
    "exercise",
    "exercises",
    "warmup",
    "warm-up",
    "warm up",
    "cool-down",
    "cooldown",
    "cool down",
    "notes",
    "rest",
}


def extract_exercise_names(plan: str) -> list[str]:
    """Pull main-work exercise names from markdown tables and bolded bullets."""
    names: list[str] = []
    seen: set[str] = set()

    for raw_line in plan.splitlines():
        name = _from_table_row(raw_line) or _from_bold_bullet(raw_line)
        if not name:
            continue
        key = name.casefold()
        if key in seen:
            continue
        seen.add(key)
        names.append(name)

    return names


def _from_table_row(line: str) -> str | None:
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None

    cells = [cell.strip() for cell in stripped.strip("|").split("|")]
    if len(cells) < 3:
        return None

    name = re.sub(r"[*_`]", "", cells[0]).strip()
    sets_cell = cells[1]
    if not name or _SEPARATOR.fullmatch(name.replace(" ", "")):
        return None
    if name.casefold() in _SKIP_NAMES:
        return None
    if len(name) > 80 or not _HAS_DIGIT.search(sets_cell):
        return None
    return name


def _from_bold_bullet(line: str) -> str | None:
    match = re.match(r"^[-*]\s+\*\*(.+?)\*\*", line.strip())
    if not match:
        return None
    name = match.group(1).strip()
    if not name or name.casefold() in _SKIP_NAMES:
        return None
    return name
