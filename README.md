# Draw the Cutest Puppy

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Kikuk00/makefun-u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Kikuk00/makefun-u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

An entry for [make.fun's **Draw the Cutest Puppy**](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
(slug `u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8`, $2 prize pool,
1st place $2).

## The picture

A golden puppy sitting up in warm sunshine on a green grass hill, its
huge round face filling most of the frame: enormous glossy brown eyes
with bright highlights, long floppy golden-brown ears, blush cheeks,
a small pink nose, a happy little mouth with its pink tongue peeking
out, and a tiny red bow on top of its head. Two big cream front paws
with pink toe beans rest at the bottom of the frame, a red yarn ball
with a loose thread waits beside one paw, and two butterflies dance
in the sunshine under a small "PUPPY LOVE" caption.

Design choices aimed at the judge's criteria:

- **Cuteness first** — one big round puppy face is the clear subject,
  filling most of the frame, nothing else competes with it.
- **Charm of the moment** — huge glossy eyes, raised happy eyebrows,
  tongue out, bow on top, yarn ball ready to play with.
- **Picture quality** — warm golden light, soft sun glow, clean
  uncluttered composition, the puppy sharp against the sky and grass.
- **Originality** — the red bow plus the yarn ball and butterflies
  give this puppy its own little story, not a plain portrait.
- **Warmth and character** — honey-gold fur, pink nose and tongue,
  daisies in the grass, a sunny day feeling all through the picture.

## How to run

Python 3.13 (or any recent Python 3), **standard library only** — no
Pillow, no numpy, no third-party packages. The PNG is written by hand
with `zlib` + `struct`; every shape is drawn procedurally and the
caption uses a tiny 5x7 bitmap font defined in the file.

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024, well under the 1 MiB gate).
Pass a path to write elsewhere, e.g. `python3 main.py /tmp/entry.png`.

The drawing is fully deterministic (fixed-seed generator only):
running `main.py` twice produces byte-identical output.
