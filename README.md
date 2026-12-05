# Advent of Code Theme for Zed

A dark theme in the colors of [Advent of Code](https://adventofcode.com): the night-sky navy of the puzzle pages, green links and gold stars.

## Variants

- **Advent of Code**: opaque.
- **Advent of Code - blurred**: translucent window chrome over a blurred desktop, with a see-through editor, panels and terminal.

## Colors

| Element | Color |
| --- | --- |
| Editor background | `#0f0f23` |
| Keywords, headings, focus borders | `#00cc00` |
| Functions, cursor, current line number | `#ffff66` |
| Types, constructors, selection | `#5f8fff` |
| Numbers, constants, enum variants | `#ff9933` |
| Strings | `#e8c49a` |
| Properties, attributes | `#9999cc` |
| Tags, `self`/`this`, errors | `#ff6b6b` |
| Comments | `#6f7fa8` |

## Install

Open the Extensions page in Zed (`cmd-shift-x`), search for **Advent of Code Theme** and click **Install**. Then open the theme selector (`cmd-k cmd-t`) and select a variant.

## Development

`themes/advent-of-code.json` comes from `scripts/generate.py`. Edit the palette there, then run:

```sh
python3 scripts/generate.py
```

To try local changes, run `zed: install dev extension` from the command palette and select this folder.

## License

MIT
