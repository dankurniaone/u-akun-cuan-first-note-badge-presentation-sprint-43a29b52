# First Note Badge Presentation

A program that draws the FIRST NOTE badge stamp from the Detail Passport as one clean 1024x1024 image, made for the make.fun FIRST NOTE: Badge Presentation Sprint.

[Bounty page](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

[![Badge](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![Rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/dankurniaone/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![Reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/dankurniaone/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

## What it does

`main.py` renders a passport-style presentation of the FIRST NOTE stamp: a large gold circular seal with the badge name, the holder name Ruu (@dankurniaone), Prelude Pass No. 0042, and the personal 8-note melody C E G A G E D C drawn on a staff with note letters underneath. Three quiet annotations point at the name, the pass number, and the melody.

## How it runs

Python 3.13, standard library only. No network, no extra packages, same bytes on every run. It hand-encodes the PNG with zlib and struct, and draws all text with a small 5x7 bitmap font defined in the code.

```sh
python3 main.py
```

That writes `/output/entry.png` (1024x1024, under 1 MiB).
