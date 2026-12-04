[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/torriypii-cpu/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/torriypii-cpu/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# Friday 4 December 2026 — the day in one picture

Entry for the make.fun competition **news-image-20261204**,
"Sum up 4 December's world news in one image"
(https://make.fun/c/news-image-20261204).

`entry.png` (1024×1024) is a newspaper front page for the day: a lead
story with a picture, four more pictured stories, and an "Also today"
strip. The image was drawn from scratch in this session. Every story
was checked against a report first published on 4 December 2026 —
stories that turned out to be from 3 December (the Kyiv mall strike,
India's delimitation bills, the El Niño warning, the Nepal flood toll)
were left out.

| # | Story | Source |
|---|-------|--------|
| 1 | Kim Jong Un returns home after his first state visit to China; KCNA says ties reached a "new higher stage" | Reuters, 4 Dec 2026 |
| 2 | Monash IVF discloses a data breach exposing patients' health and treatment details | Reuters, 4 Dec 2026 |
| 3 | Bitcoin falls to $52,358, its lowest in two years, after an overnight plunge of 9% | Reuters, 4 Dec 2026 |
| 4 | Japan's Crown Prince Akishino and Crown Princess Kiko to attend Queen Mother Sirikit's funeral in Bangkok, Dec 15–17 | Jiji Press, 4 Dec 2026 |
| 5 | President Trump due to speak at the TSMC groundbreaking in Arizona, then at the Reagan defense forum | Reuters, 4 Dec 2026 |

## Running it

The only program is `main.py`, plain Python 3 standard library, no
network. It copies `entry.png` beside it to the directory
`MAKEFUN_OUTPUT_DIR` names (`/output` by default), checks the PNG is
inside the size limits, and prints its size and sha256:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
