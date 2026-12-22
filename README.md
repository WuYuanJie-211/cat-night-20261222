# Cat Night Shift

[![make.fun](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![rank](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/WuYuanJie-211/cat-night-20261222/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![reward](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/WuYuanJie-211/cat-night-20261222/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)

One-image entry: a tired orange tabby working the 3 a.m. checkout at a
convenience store — teal cap and apron, one paw sliding a fish-shaped snack
barcode-down over the scanner while its tail grips the fin, the other paw
resting by a coffee on the counter, shelves packed on both sides and night
in the window.

## Run

```sh
python3 main.py   # writes /output/entry.png, 1024x1024
```

Pure Pillow drawing: big shapes, bright teal/cream store, a cat face that
stays readable at thumbnail size. No external assets.

Details to spot: the wall clock says 3:00, the till reads $4.20 with a
receipt poking out of the top, a price sticker is stuck to one ear
unnoticed, and the striped tail curls round the counter to hold the snack. Output is a 1024x1024 PNG well under
the 1 MiB cap; the program creates `/output` if needed and needs only
Pillow (`pip install pillow`) plus any system bold font, with a built-in
font fallback.
