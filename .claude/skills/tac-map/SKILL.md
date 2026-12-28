---
name: tac-map
description: Make or redraw a mission guide's maps in the style of the game's tac map, with real terrain from the mission's height grid. Use when adding a map to a guide, adding a guide, changing a mission's terrain or map positions, or when a map should look like the in-game tactical map.
---

# Tac map

Run from the repo root. Needs numpy, Pillow and the `../ndiv_missions` repo.

## Write the map

A map is an inline `<svg viewBox>` in a `<div class="frame">`, north up, in game metres: x east, y south. Take
positions from the mission's `src/spec.py`. Do not place them by eye.

Write marks with these classes. The script turns them into the game's symbols.

| Write | Becomes |
|---|---|
| `circle.origin` | spawn diamond (a red circle on a close-up, under 2000 wide) |
| `circle.laser` | Laser-class ring; with r over 200, a dashed herd area |
| `circle.pin` then `text.pn` | red numbered or lettered box; `pin ally` is cyan |
| `circle.pin` then an ordinary `text` | Fort-class hexagon |
| `circle.me` | flight start (a friendly square on a close-up) |
| `line.foe`, `line.route` | enemy and friendly arrows |
| `circle.search`, `circle.near` | search area, search site |
| `line.scale` (`cscale` on a close-up) | scale bar |
| `<text ...>N ↑</text>` | north arrow |

A `text` directly after an `origin`, `laser` or `foe` mark turns red. Add `class="warn"` to any other enemy label.

## Restyle it

One argument per map on the page, in order:

```
python .claude/skills/tac-map/scripts/tac_map.py bus-to-sahur/index.html terrain=../ndiv_missions/bus_to_sahur/src recolour terrain=../ndiv_missions/bus_to_sahur_2/src
python .claude/skills/tac-map/scripts/tac_map.py doorbusters/index.html contours=../ndiv_missions/best_buy_mbb/src recolour
```

- `terrain=SRC` draws the ground from `SRC/pack.py`'s `terrain()`. Re-run it after the terrain changes.
- `contours=SRC` keeps the map's picture (buildings, roads), recolours it and adds contour lines.
- `recolour` only recolours the picture.

Running again is safe: a restyled map keeps its symbols, and only `terrain=` redraws the picture. To change
positions or marks on a restyled map, edit its SVG by hand using the symbols already there. To redo a
`contours=` or `recolour` picture, start from a new source picture (the originals are in commit `d5b8a38`).

The Flatgrass Holdout field has no terrain and no picture, so it is hand-written SVG and the script does not
apply. Copy its symbols and `.tac` styles for another flat map.

## Check

1. `python i18n/apply.py <page>` must report `missing: none`.
2. `python .claude/skills/tac-map/scripts/preview.py <a temp folder> <page>`, then look at every PNG: overlapping
   or clipped labels, a mark left as a plain circle, colour words in the guide's text ("red numbers") that no
   longer match.
3. The preview is English only. Check the page itself in Chinese or Japanese and at phone width.
