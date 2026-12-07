# flop-check

A free Claude Code plugin that tells you **which step your YouTube video failed at**, so you fix that one and leave the rest alone.

| Verdict | What happened | What to change |
|---|---|---|
| CLICK | People saw it and didn't click | Title or thumbnail |
| REACH | YouTube showed it to few people | Topic, or who it's for |
| OPENING | They clicked and left before 0:30 | The opening |
| MIDDLE | They left later | The biggest drop on your curve |
| UNCLEAR | Too few viewers to tell | Nothing |

Each video is compared with your own earlier ones. The check runs on your computer with plain Python: no API key and no packages. The numbers you give Claude are read by Claude, like anything else in a chat.

## Install

```
/plugin install flop-check --marketplace syedharis14/claude-flop-check
```

Older Claude Code: `/plugin marketplace add syedharis14/claude-flop-check`, then `/plugin install flop-check@agentwright`.

## Use

Ask Claude "why did my last video flop?" and give it the 48-hour numbers from YouTube Studio for that video and at least three earlier ones: impressions, click-through rate, average percentage viewed, still watching at 0:30, views.

Or run it without Claude (the example numbers are invented):

```
python3 -I skills/flop-check/scripts/flopcheck.py examples/longs.csv --backtest
```

## What it can't do

- It doesn't predict views.
- It was built and tested on 17 videos from two small channels. Its thresholds are a starting point.
- The cause it names is the likeliest one, not proof.
- Long videos only. Shorts work differently.

## Next

- Read a YouTube Studio export directly, so nobody types numbers
- Thresholds tuned on more channels
- A separate check for Shorts

Did it get one of your videos wrong? Open an issue with the numbers and what you think happened. That is how it gets better.

MIT licence. Made on the Agentwright channel. Not affiliated with YouTube or Anthropic.
