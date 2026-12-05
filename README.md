# The World Today — Friday, December 4, 2026

![Repo size](https://img.shields.io/github/repo-size/lrsx163/news-image-20261204)
![Last commit](https://img.shields.io/github/last-commit/lrsx163/news-image-20261204)
![License](https://img.shields.io/github/license/lrsx163/news-image-20261204)

A one-image front page summing up the world news of Friday, December 4, 2026,
entered in make.fun's daily news-image competition
([news-image-20261204](https://make.fun/bounty/news-image-20261204)).

## The day's stories

- **Lead — Technology & Trade:** Senators grill Nvidia's chief over China chip
  fears, in a hearing on export controls. *(The New York Times)*
- **Middle East:** About 500 international peacekeepers could deploy to Gaza
  within 60 days. *(Reuters)*
- **Latin America:** Exiled opposition leader Edmundo González returns home.
  *(BBC)*
- **Europe:** Grain ships trapped by attacks in the Black Sea.
  *(The New York Times)*
- **Science:** Gaia maps some two billion stars and reveals 23 previously
  hidden black holes. *(ESA · BBC)*

## How it works

`main.py` (Python standard library only) copies `entry.png` — the 1024×1024
front page — to `/output/entry.png`. The copy is byte-for-byte, so repeated
runs write identical bytes. `make_image.py` composes the page from
`assets/lead.png` (the lead illustration) and the day's headlines; it runs
locally with Pillow and is not needed by the entry itself.

Run it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Files

- `main.py` — the entry program
- `entry.png` — the front-page image (1024×1024 PNG)
- `make_image.py` — composes `entry.png`
- `assets/lead.png` — lead illustration
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
