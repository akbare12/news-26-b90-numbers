# The World in One Image — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b90-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b90-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One 1024×1024 front page summing up world news on Thursday 26 November 2026:
3 heroes, 10 stories in depth, 37 more stories, a 12-pin world map and a
timeline strip — 50 stories in total. Layout V88: masthead, date check,
ALSO 3-column block, heroes beside a tall map, cards 2×5, timeline, footer.

## The three heroes

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather delay
   in parade history; high winds force a move to Sat 28 Nov, 08:30 ET.
2. **IRGC claims 2 tankers hit by mines in the Strait of Hormuz** — a
   supertanker carrying 2M barrels said ablaze off Khasab; unverified.
3. **Trump tariffs: markets rebound** — stocks rally as new tariffs on
   14 partners look milder than feared; STOXX 600 up 1.6%.

## Date check

Every story is tagged `[C]` confirmed, `[R]` reported, or `[CL]` claim /
25 Nov event. Items that happened on 25 November are marked `[CL]` with
"25 NOV" next to them; everything else happened on 26 November 2026.
Deliberately left out: COP31 failure (22 Nov), Shenzhou-24 launch
(25 Nov), Cairo tanker blast (25 Nov), Cartagena hostages freed (25 Nov).

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow.
- `main.py` is stdlib-only: it copies the committed `entry.png` into
  `$MAKEFUN_OUTPUT_DIR` and verifies its SHA-256 first.

## Verification

- `entry.png`: 1024×1024, 204144 bytes
- SHA-256: `d58d92fffae016df5f59ded4c8c5fb0ebabb215a91c71a53c825dc4f14b889ec`
- Re-rendered twice from `gen.py`: identical SHA-256 both times.
- Map-header fix (rev b90): header "WORLD MAP — EVERY PIN IS A STORY IN
  THIS IMAGE" is now drawn AFTER all land polygons (land with lat > 65
  spills above the map box and used to cover the header's middle); verified
  programmatically that navy header pixels span the full text width
  including the middle third.
- Stdlib-venv simulation (venv without Pillow, different cwd, empty out
  dir, read-only repo copy): `main.py` exits 0 and the output SHA-256
  matches `entry.png`.
