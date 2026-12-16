# Winter Floating Festival 2026

The installed Update26 WinterFloatingFestival2026 record in protoDb.bin has twelve
ordered puzzle entries (field 20). The HUD uses the first unlock on December 9
(field 6) and assumes field 7 is the exclusive end on December 31 at 23:59 UTC.
The other unlocks are December 16 and 23 at midnight UTC. Server timing could differ.

Condition.json uses indices 7 through 10 for the active checks of numbered puzzles
08 through 11. The checklist reads bit i for zero-based puzzle i, ignores higher
bits and uses only CompletedPuzzleMask. The available save had zero completions,
so this indexing is inferred from game data and tested with synthetic masks.

Labels summarize puzzle conditions, story names, mission steps and event spawns.
The first five rewards come from Clothing and Furniture localized names for the
ownership checks. Puzzles 6 and 9 use Story records 200000062 and 200000063,
whose field 13 gives item 30000076 (Festive Decoration Kit). ConditionalEvent
reward spawns give the same kit for 7, 8, 10 and 11, plus furniture 40006696
for 8. The final puzzle spawns furniture 40006690 through 40006695.
