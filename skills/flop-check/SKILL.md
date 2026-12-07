---
name: flop-check
description: Find why a YouTube long underperformed, from the channel's own 48-hour Studio numbers. Use when someone asks why a video flopped, what to change in the next one, or pastes impressions, CTR and retention for a long.
---

# Flop check (YouTube longs)

1. Keep one CSV per creator with a row per long, every row read at the same age (48 hours after publishing). Columns: `channel,id,published,title,impressions,ctr,avg_pct_viewed,at_30s,views,subs`. Dates as YYYY-MM-DD. Leave blank what wasn't read; never estimate it.
2. Run `python3 -I "${CLAUDE_PLUGIN_ROOT}/skills/flop-check/scripts/flopcheck.py" <file.csv> --channel "<name>"`. Add `--id <id>` for an older long, `--backtest` for all of them.
3. Report the first failure, the numbers behind it, and one change for the next video. Fix only the first failure.

How to read it:
- CLICK: shown, clearly clicked less than usual. Title or thumbnail.
- REACH: shown to few people without a clearly low click rate. Topic or audience.
- OPENING: clicked, then left before 0:30.
- MIDDLE: left later. Ask for the retention curve and find the biggest drop.
- UNCLEAR: inside the noise. Say so and change nothing because of it.
- NOT ENOUGH DATA: fewer than three earlier longs.

Limits to state: it compares a long with the same channel's earlier ones, so "usual" can still be small. It cannot predict views, and the cause it names is the likeliest one, not proof. Longs only; Shorts work differently.
