import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_ui_uses_unified_kaliv_brand_roles() -> None:
    css = (ROOT / "bodyrig" / "ui" / "styles.css").read_text(encoding="utf-8")
    html = (ROOT / "bodyrig" / "ui" / "index.html").read_text(encoding="utf-8")
    person = (ROOT / "bodyrig" / "ui" / "person.html").read_text(encoding="utf-8")

    assert "--bg: #0B0A09;" in css
    assert "--panel: #171411;" in css
    assert "--ember: #D4AB52;" in css
    assert "--ember-fill: #B08A3E;" in css
    assert "--signal: #48C7FF;" in css
    assert "--signal-light: #73D6FF;" in css
    assert "--signal-glow: rgba(72,199,255,.22);" in css

    assert "KALIV · MODELRIG EMBODIMENT" in html
    assert "☥" in html
    assert "KALIV · MODELRIG PERSON STUDIO" in person


def test_live_runtime_surfaces_use_signal_role() -> None:
    photoreal = (ROOT / "bodyrig" / "ui" / "photoreal_control_plane.css").read_text(encoding="utf-8")
    continuation = (ROOT / "bodyrig" / "ui" / "high_fidelity_continuation.css").read_text(encoding="utf-8")
    operator = (ROOT / "bodyrig" / "ui" / "operator_control_plane.css").read_text(encoding="utf-8")
    cockpit = (ROOT / "bodyrig" / "ui" / "person_overview_cockpit.css").read_text(encoding="utf-8")
    calibration = (ROOT / "bodyrig" / "ui" / "photoreal_calibration_status.css").read_text(encoding="utf-8")

    assert "var(--signal)" in photoreal
    assert "var(--signal-light)" in photoreal
    assert "rgba(72,199,255" in continuation
    assert "var(--signal)" in operator
    assert "var(--signal)" in cockpit
    assert "var(--signal-light)" in calibration


UI = ROOT / "bodyrig" / "ui"

# The roles, as styles.css has to declare them: once, on :root, with these
# values. The colours are Kaliv's (ModelRig assets/design/kaliv-ui-guide/
# kaliv-ui-tokens.json, schema 2.0, dark theme); Signal is BodyRig's own.
BRAND_ROLES = {
    "--bg": "#0B0A09",
    "--panel": "#171411",
    "--panel-2": "#211B16",
    "--border": "#2A2521",
    "--text": "#F3EFE6",
    "--muted": "#A89D90",
    "--ember": "#D4AB52",
    "--ember-fill": "#B08A3E",
    "--on-ember": "#2B1C05",
    "--signal": "#48C7FF",
    "--signal-light": "#73D6FF",
    "--signal-strong": "#159FDB",
    "--signal-deep": "#0B5F8C",
    "--signal-glow": "rgba(72,199,255,.22)",
    "--accent": "var(--ember)",
    "--accent-2": "var(--ember-fill)",
    "--danger": "#C96B5D",
    "--ok": "#77836D",
}

# Every colour a BodyRig UI file may name. Nothing else is allowed, so a second
# palette cannot arrive one literal at a time.
KALIV_COLOURS = {
    "0B0A09": "canvas", "120E0A": "sheet", "14110E": "surfaceDim", "171411": "surface",
    "211B16": "elevated", "2A2521": "border", "2F2A24": "userBubbleBorder", "857A6C": "caps",
    "8A8073": "faint", "A89D90": "muted", "E9DFCA": "textSoft", "F3EFE6": "text",
    "D4AB52": "accent", "B08A3E": "gold.fill", "2B1C05": "gold.on",
    "77836D": "ok", "A08050": "warn", "C96B5D": "danger",
}
SIGNAL_COLOURS = {"48C7FF": "signal", "73D6FF": "signal-light", "159FDB": "signal-strong", "0B5F8C": "signal-deep"}
SHADOW_AND_OVERLAY = {"000000": "black", "FFFFFF": "white"}
ALLOWED_COLOURS = {**KALIV_COLOURS, **SIGNAL_COLOURS, **SHADOW_AND_OVERLAY}

# --- CSS reading for the colour contract -------------------------------------
# The same helpers are used, word for word, by BodyRig's and VoiceRig's UI
# contract tests. They read CSS the way a browser would for this purpose:
# comments are dropped, at-rules that group rules are entered, and a rule is a
# selector with a list of declarations.

CSS_NAMED_COLOURS = frozenset("""
aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown
burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan
darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid
darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet
deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro
ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki
lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow
lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray
lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine
mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise
mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive olivedrab
orange orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru
pink plum powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown
seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan
teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen
""".split())
# System colours and the other ways CSS can name a colour without a literal.
CSS_SYSTEM_COLOURS = frozenset("""
accentcolor accentcolortext activetext buttonborder buttonface buttontext canvas canvastext field
fieldtext graytext highlight highlighttext linktext mark marktext selecteditem selecteditemtext
visitedtext
""".split())
COLOUR_FUNCTIONS_REFUSED = frozenset(
    "hsl hsla hwb lab lch oklab oklch color color-mix device-cmyk light-dark contrast-color".split()
)


def css_without_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)


def css_declarations(body: str) -> list[tuple[str, str]]:
    """`a: b; c: d` as [(a, b), (c, d)], splitting only on top-level semicolons."""
    parts: list[str] = []
    depth = 0
    quote = ""
    current = ""
    for char in body:
        if quote:
            current += char
            if char == quote:
                quote = ""
            continue
        if char in "\"'":
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth = max(0, depth - 1)
        elif char == ";" and depth == 0:
            parts.append(current)
            current = ""
            continue
        current += char
    parts.append(current)
    found = []
    for part in parts:
        name, colon, value = part.partition(":")
        if colon and name.strip():
            found.append((name.strip().lower() if not name.strip().startswith("--") else name.strip(), " ".join(value.split())))
    return found


def css_rules(css: str) -> list[tuple[str, list[tuple[str, str]]]]:
    """Every rule in source order as (selector, declarations); grouping at-rules are entered."""
    css = css_without_comments(css)
    rules: list[tuple[str, list[tuple[str, str]]]] = []

    def walk(text: str) -> None:
        position = 0
        while True:
            open_at = text.find("{", position)
            if open_at == -1:
                return
            depth = 1
            cursor = open_at + 1
            while cursor < len(text) and depth:
                depth += {"{": 1, "}": -1}.get(text[cursor], 0)
                cursor += 1
            prelude = " ".join(text[position:open_at].split())
            body = text[open_at + 1:cursor - 1]
            if "{" in body:
                walk(body)
            else:
                rules.append((prelude, css_declarations(body)))
            position = cursor

    walk(css)
    return rules


def colours_in(value: str) -> tuple[list[str], list[str]]:
    """(RRGGBB of every colour literal in a CSS value, everything that names a colour another way)."""
    value = re.sub(r"url\([^)]*\)", " ", value)
    value = re.sub(r"\"[^\"]*\"|'[^']*'", " ", value)
    value = re.sub(r"var\(\s*--[A-Za-z0-9_-]+\s*", "var(", value)
    literals: list[str] = []
    refused: list[str] = []
    for match in re.finditer(r"#([0-9A-Fa-f]+)\b", value):
        digits = match.group(1)
        if len(digits) in (3, 4):
            literals.append("".join(char * 2 for char in digits[:3]).upper())
        elif len(digits) in (6, 8):
            literals.append(digits[:6].upper())
        else:
            refused.append(match.group(0))
    for match in re.finditer(r"(?<![\w-])([A-Za-z][A-Za-z0-9-]*)\(", value):
        name = match.group(1).lower()
        if name not in ("rgb", "rgba") and name not in COLOUR_FUNCTIONS_REFUSED:
            continue
        depth = 1
        cursor = match.end()
        while cursor < len(value) and depth:
            depth += {"(": 1, ")": -1}.get(value[cursor], 0)
            cursor += 1
        call = value[match.start():cursor]
        channels = re.fullmatch(
            r"rgba?\(\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*(?:[,/]\s*[\d.]+%?\s*)?\)", call, flags=re.IGNORECASE
        )
        if name in ("rgb", "rgba") and channels and all(int(part) <= 255 for part in channels.groups()):
            literals.append("%02X%02X%02X" % tuple(int(part) for part in channels.groups()))
        else:
            refused.append(call)
    words = re.sub(r"[A-Za-z][A-Za-z0-9-]*\(", " (", value)
    for word in re.findall(r"(?<![\w#.-])[A-Za-z][A-Za-z-]*(?![\w(-])", words):
        if word.lower() in CSS_NAMED_COLOURS or word.lower() in CSS_SYSTEM_COLOURS:
            refused.append(word)
    return literals, refused
# --- end of the shared helpers ------------------------------------------------


def _css_sources() -> list[tuple[str, list[tuple[str, list[tuple[str, str]]]]]]:
    """Every place CSS can come from in bodyrig/ui, as (where, rules).

    Stylesheets, <style> elements, style="" attributes in pages and in markup
    that JavaScript builds, and SVG presentation attributes.
    """
    sources = []
    for path in sorted(UI.iterdir()):
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".css":
            sources.append((path.name, css_rules(text)))
        if path.suffix in {".html", ".js"}:
            for block in re.findall(r"<style[^>]*>(.*?)</style>", text, flags=re.DOTALL | re.IGNORECASE):
                sources.append((f"{path.name} <style>", css_rules(block)))
            inline = [
                ("style attribute", css_declarations(match.group(2)))
                for match in re.finditer(r"""style\s*=\s*(["'])(.*?)\1""", text, flags=re.DOTALL)
            ]
            inline += [
                (f"{match.group(1)} attribute", [(match.group(1), match.group(3))])
                for match in re.finditer(
                    r"""(?<![\w-])(fill|stroke|stop-color|flood-color|lighting-color|color|bgcolor)\s*=\s*(["'])(.*?)\2""", text
                )
            ]
            if inline:
                sources.append((f"{path.name} attributes", inline))
    return sources


def _normal(value: str) -> str:
    return re.sub(r"\s+", "", value).upper()


def test_brand_roles_are_declared_once_on_root_in_styles_css_with_the_kaliv_values() -> None:
    """A role declared a second time wins the cascade, wherever it is declared.

    The first Person Studio skin did it from a stylesheet loaded last; a second
    :root block at the end of styles.css, a <style> element or a style=""
    attribute would do the same, and the substring test above would stay green.
    """
    found = [
        (where, selector, name, value)
        for where, rules in _css_sources()
        for selector, declarations in rules
        for name, value in declarations
        if name in BRAND_ROLES
    ]
    assert sorted(name for _, _, name, _ in found) == sorted(BRAND_ROLES), "each role is declared exactly once"
    for where, selector, name, value in found:
        assert (where, selector) == ("styles.css", ":root"), f"{name} is declared in {where} on {selector}"
        assert _normal(value) == _normal(BRAND_ROLES[name]), f"{name} is {value}"


def test_javascript_does_not_set_a_brand_role() -> None:
    names = "|".join(re.escape(name) for name in sorted(BRAND_ROLES, key=len, reverse=True))
    for path in sorted(UI.glob("*.js")):
        text = path.read_text(encoding="utf-8")
        assert not re.search(rf"(?<![\w-])({names})(?![\w-])\s*[:,]", text), path.name
        assert not re.search(rf"""setProperty\(\s*["'`]({names})["'`]""", text), path.name


def test_javascript_sets_no_colour_of_its_own() -> None:
    """Scripts move and size things; the colour of a state belongs to a class in a stylesheet."""
    colour_property = re.compile(
        r"""\.style\.(color|background|backgroundColor|backgroundImage|border\w*Color|border|outline\w*|"""
        r"""boxShadow|textShadow|fill|stroke|caretColor|accentColor|cssText)\s*=|"""
        r"""setProperty\(\s*["'`](color|background\S*|border\S*|outline\S*|box-shadow|text-shadow|fill|stroke)["'`]|"""
        r"""setAttribute\(\s*["'`](style|fill|stroke|stop-color|color)["'`]"""
    )
    offenders = [
        f"{path.name}:{number}"
        for path in sorted(UI.glob("*.js"))
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if colour_property.search(line)
    ]
    assert offenders == []


def test_person_studio_loads_the_brand_roles_first_and_the_skin_last() -> None:
    person = (UI / "person.html").read_text(encoding="utf-8")
    sheets = re.findall(r'<link rel="stylesheet" href="/ui/([^"]+)">', person)
    assert sheets[0] == "styles.css"
    assert sheets[-1] == "person_studio_futuristic.css"


def test_every_colour_is_a_kaliv_role_a_signal_role_or_black_or_white() -> None:
    """The contract, not a list of colours that were once removed.

    Hex and rgb()/rgba() literals have to be on the list above. Every other way
    of naming a colour is refused outright: a colour keyword, hsl(), oklch(),
    color(), color-mix() and the rest cannot be held to a list of values.
    """
    off_list: list[str] = []
    refused: list[str] = []
    used: set[str] = set()
    for where, rules in _css_sources():
        for selector, declarations in rules:
            for name, value in declarations:
                literals, other = colours_in(value)
                used.update(literals)
                off_list += [f"{where}: {selector} {{ {name}: #{literal} }}" for literal in literals if literal not in ALLOWED_COLOURS]
                refused += [f"{where}: {selector} {{ {name}: {item} }}" for item in other]
    assert off_list == []
    assert refused == []
    assert set(KALIV_COLOURS) <= used, "a Kaliv colour on the list that nothing uses is a leftover"
    assert set(SIGNAL_COLOURS) <= used
