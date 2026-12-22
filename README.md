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

The image is drawn entirely in code with Pillow — no external assets.
It is rendered at 2x and downscaled for smooth edges, with a large
high-contrast cat face that reads instantly at thumbnail size.

## How to run

```sh
python3 main.py
```

Writes a deterministic 1024x1024 PNG to `/output/entry.png`
(creating `/output` if needed, mode 0644, under 1 MiB).
Requires Python 3 and Pillow. A system bold font is used for the small
till/clock/sign details, with Pillow's built-in font as fallback.
The program never writes into the repository and exits 0 on success.
