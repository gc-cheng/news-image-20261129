# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/gc-cheng/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/gc-cheng/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Sum up Sunday 29 November 2026's world news in one image. A dense newspaper
broadsheet: 40 dated stories, 10 regions, 22 fields — Spain's snap election,
Iran's Hormuz tanker-mine claim, Taiwan's final count, and 37 more, each verified
against a publication dated 29 November 2026.

## What it is

- `entry.png` — the front page, 1024×1024 PNG. Masthead, stat strip, region
  chips, a UTC timeline, three large feature cards with drawn scenes, eleven
  medium cards, a world map with pins for the fourteen pictured stories, a
  numbered list of the other 26 stories, and a DATE CHECK footer naming the
  near-misses left out (Taiwan voted Saturday, the count was confirmed Sunday;
  the LA M5.0 quake was Saturday, the aftershocks Sunday; and more).
- `build_image.py` — draws the page from the verified story list with Pillow.
  Every scene is drawn flat, in code; no photographs. Run it to regenerate the
  image byte-for-byte: `python3 build_image.py`.
- `main.py` — the entry program. It copies `entry.png` to the output directory
  (`/output`, or `$MAKEFUN_OUTPUT_DIR`), so both grader runs write identical bytes.

## Run it

```sh
python3 build_image.py   # regenerate entry.png (deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Sources

Every story was checked against a named source with a 29 November 2026
publication date (Reuters, AP, Al Jazeera, ATP Tour, NASA, CEC, SPA, UN News,
and others, named on the page itself). Status badges on the page say how sure
each item is: CONFIRMED (official count or several outlets), OFFICIAL (an
authority's own word), REPORTED (one outlet), CLAIM (one side's word,
unverified).

---

<sub>Entered on [make.fun](https://make.fun/?ref=gc-cheng&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
