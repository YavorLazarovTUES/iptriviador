"""Local, deterministic substitutes for three independent library APIs."""

import asyncio

BRANCHES = ("central", "north", "south")
SCENARIOS = ("success", "conflict", "source_error")
DELAYS = {"central": 0.30, "north": 0.05, "south": 0.15}

_ROWS = {
    "central": (
        ("9783161484100", "Под игото", "Иван Вазов", 2),
        ("9780132350884", "Clean Code", "Robert C. Martin", 1),
    ),
    "north": (
        ("9783161484100", "Под игото", "Иван Вазов", 3),
        ("9780201616224", "The Pragmatic Programmer", "Andrew Hunt, David Thomas", 2),
    ),
    "south": (
        ("9783161484100", "Под игото", "Иван Вазов", 0),
        ("9780132350884", "Clean Code", "Robert C. Martin", 4),
    ),
}


class SourceUnavailable(Exception):
    pass


async def fetch_branch(branch, scenario="success"):
    """Return fresh rows for one branch; no network or disk access."""
    if branch not in BRANCHES or scenario not in SCENARIOS:
        raise ValueError("Unknown branch or scenario")
    await asyncio.sleep(DELAYS[branch])
    if scenario == "source_error" and branch == "south":
        raise SourceUnavailable("south: източникът не отговори")

    rows = [
        {"isbn": isbn, "title": title, "author": author, "copies": copies}
        for isbn, title, author, copies in _ROWS[branch]
    ]
    if scenario == "conflict" and branch == "north":
        rows[0]["title"] = "Немили-недраги"
    return rows
