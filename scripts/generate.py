import json, copy, os

# Palette from the Advent of Code 2026 rail visualizer (adventofcode.com colors).
BG, DEEP, SURF = "#0f0f23", "#0a0a1a", "#10101a"
LINE, DIMMER, FAINT = "#333340", "#3b3b52", "#262640"
# Fill for cards, inputs and buttons (agent panel tool calls, code blocks):
# one step above the panels, so sections stay quiet.
RAISED = "#15152b"
# Pane and panel borders: a dim purple, darker than LINE.
BORDER = "#2e263b"
TEXT, BRIGHT, DIM, NARR = "#cccccc", "#ffffff", "#666666", "#9a9ab5"
GREEN, GREEN_HI, GOLD, SILVER = "#009900", "#00cc00", "#ffff66", "#9999cc"
RED, RED_SOFT, RED_LIGHT = "#ff0000", "#d93a3a", "#ff6b6b"
BLUE, ORANGE, CYAN = "#5f8fff", "#ff9933", "#66d9ef"
RUST, STEEL, SNOW, SNOW_DIM, SAND, JEANS, COAT = "#b4622f", "#8f97ad", "#e6ecff", "#5a6080", "#e8c49a", "#6f7fa8", "#c9cce0"

def tint(color, alpha, base=BG):
    """Opaque color: `color` at `alpha` (0-1) over `base`. Popovers need this,
    because a translucent fill lets the code behind them show through."""
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(bb + (cc - bb) * alpha):02x}" for cc, bb in zip(c, b))

def s(color, italic=False, bold=False):
    d = {"color": color}
    if italic: d["font_style"] = "italic"
    if bold: d["font_weight"] = 700
    return d

syntax = {
    "attribute": s(SILVER), "boolean": s(ORANGE), "comment": s(JEANS, italic=True),
    "comment.doc": s(STEEL, italic=True), "constant": s(ORANGE), "constructor": s(BLUE),
    "embedded": s(TEXT), "emphasis": s(BRIGHT, italic=True), "emphasis.strong": s(BRIGHT, bold=True),
    "enum": s(ORANGE), "function": s(GOLD), "hint": s(JEANS), "keyword": s(GREEN_HI),
    "label": s(CYAN), "link_text": s(GREEN_HI), "link_uri": s(GREEN), "number": s(ORANGE),
    "operator": s(TEXT), "predictive": s(SNOW_DIM, italic=True), "preproc": s(RUST),
    "primary": s(TEXT), "property": s(SILVER), "punctuation": s(STEEL),
    "punctuation.bracket": s(STEEL), "punctuation.delimiter": s(STEEL),
    "punctuation.list_marker": s(GREEN_HI), "punctuation.special": s(RED_LIGHT),
    "string": s(SAND), "string.escape": s(CYAN), "string.regex": s(CYAN),
    "string.special": s(ORANGE), "string.special.symbol": s(ORANGE), "tag": s(RED_LIGHT),
    "text.literal": s(SAND), "title": s(GREEN_HI, bold=True), "type": s(BLUE),
    "type.builtin": s(CYAN), "variable": s(TEXT), "variable.special": s(RED_LIGHT, italic=True),
    "variant": s(ORANGE), "lifetime": s(CYAN),
}

players = [{"cursor": c, "background": c, "selection": c + "33"} for c in
           [GOLD, GREEN_HI, BLUE, RED_LIGHT, ORANGE, CYAN, SILVER, SAND]]
players[0]["selection"] = BLUE + "38"

style = {
    "accents": [GREEN_HI, GOLD, BLUE, RED_LIGHT, ORANGE, CYAN, SILVER],
    "background.appearance": "opaque",
    "background": DEEP,
    "border": BORDER, "border.variant": FAINT, "border.focused": GREEN, "border.selected": GREEN,
    "border.transparent": "#00000000", "border.disabled": FAINT,
    "elevated_surface.background": SURF, "surface.background": DEEP,
    "element.background": RAISED, "element.hover": FAINT, "element.active": LINE,
    "element.selected": FAINT, "element.disabled": SURF,
    "drop_target.background": GREEN + "26",
    "ghost_element.background": "#00000000", "ghost_element.hover": "#ffffff0d",
    "ghost_element.active": "#ffffff1a", "ghost_element.selected": "#ffffff14",
    "ghost_element.disabled": "#00000000",
    "text": TEXT, "text.muted": NARR, "text.placeholder": DIM, "text.disabled": DIMMER,
    "text.accent": GREEN_HI,
    "icon": TEXT, "icon.muted": NARR, "icon.disabled": DIMMER, "icon.placeholder": DIM,
    "icon.accent": GREEN_HI,
    "status_bar.background": DEEP, "title_bar.background": DEEP,
    "title_bar.inactive_background": DEEP, "toolbar.background": BG,
    "tab_bar.background": DEEP, "tab.inactive_background": DEEP, "tab.active_background": BG,
    "search.match_background": GOLD + "33",
    "panel.background": DEEP, "panel.focused_border": GREEN,
    "panel.indent_guide": FAINT, "panel.indent_guide_active": DIMMER,
    "panel.indent_guide_hover": DIMMER,
    "panel.overlay_background": DEEP, "panel.overlay_hover": FAINT,
    "pane.focused_border": GREEN, "pane_group.border": BORDER,
    "scrollbar.thumb.background": "#9999cc26", "scrollbar.thumb.hover_background": "#9999cc40",
    "scrollbar.thumb.border": "#00000000", "scrollbar.track.background": "#00000000",
    "scrollbar.track.border": "#00000000",
    "minimap.thumb.background": "#9999cc1a", "minimap.thumb.hover_background": "#9999cc29",
    "minimap.thumb.active_background": "#9999cc38", "minimap.thumb.border": "#9999cc1f",
    "editor.foreground": TEXT, "editor.background": BG, "editor.gutter.background": BG,
    "editor.subheader.background": SURF, "editor.active_line.background": "#ffffff08",
    "editor.highlighted_line.background": FAINT,
    "editor.line_number": DIMMER, "editor.active_line_number": GOLD,
    "editor.hover_line_number": NARR,
    "editor.invisible": FAINT, "editor.wrap_guide": "#ffffff0d",
    "editor.active_wrap_guide": "#ffffff1a",
    "editor.indent_guide": FAINT, "editor.indent_guide_active": DIMMER,
    "editor.document_highlight.read_background": BLUE + "1f",
    "editor.document_highlight.write_background": GREEN_HI + "26",
    "editor.document_highlight.bracket_background": GOLD + "1f",
    "link_text.hover": "#99ff99",
    "conflict": ORANGE, "conflict.background": ORANGE + "1a", "conflict.border": ORANGE + "4d",
    "created": GREEN_HI, "created.background": GREEN_HI + "1a", "created.border": GREEN_HI + "4d",
    "deleted": RED_SOFT, "deleted.background": RED + "1a", "deleted.border": RED_SOFT + "4d",
    "error": RED_LIGHT, "error.background": tint(RED, 0.12), "error.border": RED_SOFT + "66",
    "hidden": DIM, "hidden.background": SURF, "hidden.border": FAINT,
    "hint": JEANS, "hint.background": tint(JEANS, 0.12), "hint.border": JEANS + "4d",
    "ignored": DIM, "ignored.background": SURF, "ignored.border": FAINT,
    "info": BLUE, "info.background": tint(BLUE, 0.12), "info.border": BLUE + "4d",
    "modified": BLUE, "modified.background": BLUE + "1a", "modified.border": BLUE + "4d",
    "predictive": SNOW_DIM, "predictive.background": SURF, "predictive.border": FAINT,
    "renamed": CYAN, "renamed.background": CYAN + "1a", "renamed.border": CYAN + "4d",
    "success": GREEN_HI, "success.background": GREEN_HI + "1a", "success.border": GREEN_HI + "4d",
    "unreachable": DIM, "unreachable.background": SURF, "unreachable.border": FAINT,
    "warning": ORANGE, "warning.background": tint(ORANGE, 0.12), "warning.border": ORANGE + "4d",
    "version_control.added": GREEN_HI, "version_control.modified": BLUE,
    "version_control.deleted": RED_SOFT, "version_control.conflict": ORANGE,
    "version_control.ignored": DIM, "version_control.renamed": CYAN,
    "terminal.background": BG, "terminal.foreground": TEXT, "terminal.bright_foreground": BRIGHT,
    "terminal.dim_foreground": DIM,
    "terminal.ansi.black": FAINT, "terminal.ansi.bright_black": DIM, "terminal.ansi.dim_black": FAINT,
    "terminal.ansi.red": RED_SOFT, "terminal.ansi.bright_red": RED_LIGHT, "terminal.ansi.dim_red": "#6e1d1d",
    "terminal.ansi.green": GREEN, "terminal.ansi.bright_green": GREEN_HI, "terminal.ansi.dim_green": "#004d00",
    "terminal.ansi.yellow": "#d9d94c", "terminal.ansi.bright_yellow": GOLD, "terminal.ansi.dim_yellow": "#6b6b26",
    "terminal.ansi.blue": BLUE, "terminal.ansi.bright_blue": "#8fb0ff", "terminal.ansi.dim_blue": "#2f4780",
    "terminal.ansi.magenta": SILVER, "terminal.ansi.bright_magenta": COAT, "terminal.ansi.dim_magenta": "#4d4d66",
    "terminal.ansi.cyan": CYAN, "terminal.ansi.bright_cyan": "#a6ecf8", "terminal.ansi.dim_cyan": "#336d78",
    "terminal.ansi.white": TEXT, "terminal.ansi.bright_white": BRIGHT, "terminal.ansi.dim_white": DIM,
    "players": players,
    "syntax": syntax,
}

# Blurred variant: translucent chrome with a see-through editor, panels and terminal.
blurred = copy.deepcopy(style)
blurred.update({
    "background.appearance": "blurred",
    "background": "#0a0a1aE3", "surface.background": "#0a0a1aE3",
    "title_bar.background": "#0a0a1aE3", "status_bar.background": "#0a0a1aE3",
    "panel.background": "#00000000", "panel.overlay_background": DEEP,
    "editor.background": "#0f0f2300", "editor.gutter.background": "#0f0f2300",
    "terminal.background": "#0f0f2300",
    "editor.active_line.background": "#2626409E", "element.hover": "#2626409E",
    "toolbar.background": "#0f0f2357", "tab_bar.background": "#0a0a1a57",
    "tab.inactive_background": "#10101a57", "tab.active_background": "#0f0f2357",
})

theme = {
    "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
    "name": "Advent of Code",
    "author": "Manan Tank",
    "themes": [
        {"name": "Advent of Code", "appearance": "dark", "style": style},
        {"name": "Advent of Code - blurred", "appearance": "dark", "style": blurred},
    ],
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "themes", "advent-of-code.json")
with open(out, "w") as f:
    json.dump(theme, f, indent=2)
    f.write("\n")
print(out)
