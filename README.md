# World's Worst Alarm Clock: Wake the Cat

[![make.fun](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/vedreal/worst-alarm-cat-01/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/vedreal/worst-alarm-cat-01/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

One caption-free funny image: a hopeless alarm clock trying everything to
wake an impossibly sleepy orange cat.

The gag: the cat has demoted the alarm clock to furniture. A huge orange cat
is draped blissfully over the little clock, cheek sunk onto one bell, the
other bell buried under its belly, one paw dangling as dead weight, sleep
bubbles rising from its nose. Underneath, the squashed clock screams
silently, eyes bulging up at the cat, crashing cymbals, kicking its legs and
sweating. A fallen megaphone on the rug says it already tried that too.
There is no text of any kind in the picture: no letters, no numerals (tick
marks only), sleep bubbles instead of "Zzz".

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (falling back to `./entry.png` if `/output` is not
writable): a 1024x1024 PNG, well under the 1 MiB gate, drawn entirely with
PIL vector shapes supersampled 2x for smooth edges. If PIL is unavailable,
a stdlib fallback copies the committed pre-rendered `entry.png` instead, so
the entry still produces the same picture. The program asserts the
size and byte limit before exiting. Candidate concepts and scoring against
the judge criteria are in `NOTES.md`.
