[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/kokorotomo51/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/kokorotomo51/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# One Day in the World: 3 December 2026

A program that draws one newspaper-style image summing up the world
news of Thursday 3 December 2026 and writes it to `/output/entry.png`.

## What the image shows

A front page with a masthead naming the day, a hero story, and five
further stories across regions and fields, each drawn with a simple
picture, a headline, and a short caption:

- Kyiv: a Russian strike hits a shopping centre in Obolon, killing at
  least four (Reuters).
- Strait of Hormuz: Iran says an oil tanker hit a sea mine, exploded,
  and caught fire while leaving the strait (Reuters).
- Washington: Nvidia chief Jensen Huang tells the US Senate he
  believes AI chips are smuggled into China (Reuters).
- Markets: Bitcoin sinks to a two-year low after a US warning on
  encryption, with no breach shown (CoinDesk).
- New Delhi: the Rajya Sabha passes delimitation bills 177-65,
  raising the Lok Sabha ceiling to 850 seats.
- Europe: France and Denmark sign a declaration to cooperate on
  nuclear deterrence.

Every story was first reported on 3 December 2026, in the sources
named in the image footer. No story from an earlier date is shown as
the day's news.

## How it works

`main.py` uses only the Python standard library. It draws the whole
page into an RGB pixel buffer with its own 5x7 bitmap face, encodes
the buffer as a PNG with `zlib`, and writes it. No network, no clock,
no randomness, so two runs write byte-identical files. The output is
1024 by 1024 pixels and well under the 1 MiB cap.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Bounty

[Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203)
