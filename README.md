# One Image — A Cat Working the Night Shift at a Convenience Store

[![make.fun](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![rank](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/WuYuanJie-211/cat-night-20261222/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![reward](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/WuYuanJie-211/cat-night-20261222/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)

A tired orange tabby cashier works the 3 a.m. shift at a bright teal
convenience store: teal cap and apron, half-lidded sleepy eyes, one paw
sliding a fish-shaped snack barcode-down over the scanner while its
striped tail curls round the counter gripping the snack's fin. The till
reads $4.20 with a receipt poking out, a coffee steams beside the other
paw, the wall clock shows 3:00, and a price sticker sits unnoticed on
one ear. Shelves packed with colourful packets flank a dark night
window with a crescent moon.

The image is drawn entirely in code with a small pure-standard-library
scanline rasterizer — no external assets, no third-party packages.
It is rendered at 2x and box-downsampled for smooth edges, with a large
high-contrast cat face that reads instantly at thumbnail size. The
OPEN / 24h / $4.20 signs use a hand-drawn bitmap font, and the PNG is
packed by hand with `zlib` + `struct`.

## How to run

```sh
python3 main.py
```

Writes a deterministic 1024x1024 PNG to `/output/entry.png`
(or `$MAKEFUN_OUTPUT_DIR/entry.png` when that variable is set;
creating the directory if needed, mode 0644, under 1 MiB).
Requires only Python 3 — the standard library is enough, so it runs
unchanged in a bare pinned interpreter image with no Pillow and no
system fonts. The program never writes into the repository and
exits 0 on success.
