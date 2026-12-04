# news-image-20261203

One 1024x1024 PNG that sums up the world's news of Thursday 3 December 2026,
drawn entirely with PIL primitives.

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/jihoonbaee/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/jihoonbaee/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

## What it is

A magazine-cover front page for a single day. It names the day
(`3 DECEMBER 2026`), carries the Kyiv shopping-centre strike as the lead, then
groups 36 dated stories into six editorial bands (Europe, Middle East, Americas,
Asia-Pacific, Africa, Planet & Tech) spanning 11 tagged regions (Europe, Middle
East, North America, Latin America, Africa, Asia, Pacific, Space, Climate,
Finance, Global), each with an icon drawn from shapes, a short headline and a
one-line summary. A "DAY IN NUMBERS" block and a dotted world strip with
per-region counts give the breadth at a glance, and a "NOT 3 DECEMBER" strip
lists four events that happened on other days so they are not mistaken for
3 December news.

## Build

```sh
python3 gen.py        # writes entry.png and entry-300.png
python3 main.py       # copies entry.png to $MAKEFUN_OUTPUT_DIR or /output
```

`gen.py` needs Pillow and the DejaVu fonts under `/usr/share/fonts`.
`main.py` uses only the standard library.

## License

MIT, see LICENSE.
