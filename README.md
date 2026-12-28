# NDIV MBB mission guides

Walkthroughs for my custom NDIV missions, served with GitHub Pages: https://moistbobo.github.io/ndiv-mbb-mission-guides/

- [MLUA: DoorBusters](https://moistbobo.github.io/ndiv-mbb-mission-guides/doorbusters/) (full spoilers)
- [MLUA: Bus to Sahur](https://moistbobo.github.io/ndiv-mbb-mission-guides/bus-to-sahur/), Side A and Side B (full spoilers)
- [Flatgrass Holdout](https://moistbobo.github.io/ndiv-mbb-mission-guides/flatgrass-holdout/) (full spoilers)

For a new mission, add its title card in `index.html`: an MLUA mission under "MLUA story guides", with a step in the flowchart in `story/index.html`, and any other mission under "Custom Mission guides". Keep existing `data-id` values, because players' browsers remember completed missions by them. A guide gets its completed box from a `.finish` block with the same `data-id`, and `done.js`.

The F-15 model shown in Side B is by EXcalibur117, used with permission.

## Updating

After replacing a page, run `python i18n/apply.py bus-to-sahur/index.html doorbusters/index.html flatgrass-holdout/index.html index.html story/index.html`. It adds the language and theme dropdowns and lists any text that still needs a translation in `i18n/strings.json` (Simplified Chinese, Traditional Chinese, Japanese).
