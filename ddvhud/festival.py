"""Winter Floating Festival 2026, offline schedule and puzzle order from FloatingFestivalData."""
import math
from datetime import datetime, timezone

# Update26.WinterFloatingFestival2026 in protoDb.bin. Field 6 and 7 are the assumed
# playable window (UTC), field 20 repeats in puzzle order with unlock times and
# completion conditions. Condition.json uses zero-based indices 7–10 for puzzles
# 08–11. See docs/research/winter-festival.md for the mask and reward evidence.
END = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)
PUZZLES = (
    (9, "Winter memory", "Taupe Winter Hat"),
    (9, "Chocolate fountain", "Winter Chocolate Fountain"),
    (9, "Snowman levers", "Dapper Snowman"),
    (9, "Colored lampposts", "Printed Winter Leggings"),
    (9, "Snowman quiz", "Taupe Winter Coat"),
    (9, "Toontown entrance", "Festive Decoration Kit"),
    (9, "Four dials", "Festive Decoration Kit"),
    (16, "Gazebo blueprint", "Minnie's Floral Gazebo + Festive Decoration Kit"),
    (16, "Toontown fountain", "Festive Decoration Kit"),
    (23, "Teddy quiz", "Festive Decoration Kit"),
    (23, "Husky trail", "Festive Decoration Kit"),
    (23, "Festive decorations", "Festive gazebo, water tower, lamppost, clock, tree and mailbox"),
)


def winter_festival(mask, now):
    if mask is None or not END.replace(day=9, hour=0, minute=0) <= now < END:
        return None
    puzzles = []
    for i, (day, title, reward) in enumerate(PUZZLES):
        done = bool(mask & (1 << i))
        locked = now < datetime(2026, 12, day, tzinfo=timezone.utc) and not done
        puzzles.append({"title": title, "done": done, "reward": reward,
                        "opens": f"Dec {day}" if locked else None})
    return {"title": "Winter Floating Festival", "days_left": math.ceil((END - now).total_seconds() / 86400),
            "puzzles": puzzles}
