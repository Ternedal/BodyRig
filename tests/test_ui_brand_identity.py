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
# --- markup reading -------------------------------------------------------------
# Pages, and markup that scripts build, are read as text. The patterns follow
# how a browser reads the same text: an end tag may carry whitespace and more
# before its ">", an element left open runs to the end of the text, and an
# attribute value may be quoted either way or not at all.

COLOUR_ATTRIBUTES = ("fill", "stroke", "stop-color", "flood-color", "lighting-color", "color", "bgcolor")
PRESENTATION_ATTRIBUTES = ("style",) + COLOUR_ATTRIBUTES


def raw_text_elements(text: str, tag: str) -> list[str]:
    """The contents of every <style> or <script> element in a text."""
    pattern = rf"<{tag}\b[^>]*>(.*?)(?:</{tag}(?=[\t\n\f\r />])[^>]*>|\Z)"
    return [match.group(1) for match in re.finditer(pattern, text, flags=re.DOTALL | re.IGNORECASE)]


def attribute_values(text: str, names: tuple[str, ...] | str) -> list[tuple[str, str, bool]]:
    """(name, value, quoted) wherever a text sets one of the attributes: name="…", name='…' or name=….

    `names` is a tuple of attribute names, or a pattern for them.
    """
    which = names if isinstance(names, str) else "|".join(re.escape(name) for name in names)
    pattern = rf"""(?<![\w$-])({which})\s*=\s*(?:\\?(["'])(.*?)\\?\2|([^\s"'`=<>\\]+))"""
    return [
        (match.group(1).lower(), match.group(3) if match.group(2) else match.group(4), bool(match.group(2)))
        for match in re.finditer(pattern, text, flags=re.DOTALL | re.IGNORECASE)
    ]


def markup_css_sources(name: str, text: str) -> list[tuple[str, list[tuple[str, list[tuple[str, str]]]]]]:
    """The CSS in a page, or in markup a script builds: <style> elements, style attributes, colour attributes."""
    sources = [(f"{name} <style>", css_rules(block)) for block in raw_text_elements(text, "style")]
    inline = [("style attribute", css_declarations(value)) for _, value, _ in attribute_values(text, ("style",))]
    inline += [
        (f"{attribute} attribute", [(attribute, value)]) for attribute, value, _ in attribute_values(text, COLOUR_ATTRIBUTES)
    ]
    if inline:
        sources.append((f"{name} attributes", inline))
    return sources


# --- script reading for the colour contract ------------------------------------
# A script may move, size and show things. The colour of a state belongs to a
# class in a stylesheet. So what a script may do to presentation is a closed
# list, and everything else is refused. This is a restriction on how scripts
# are written, read from their text; it is not an analysis of what they do when
# they run. Comments and strings are read like code, on purpose: in doubt, red.
#
# What a reading of the text cannot see: a script that hides the word, as in
# element["st" + "yle"], or that is fetched and run from somewhere else at run
# time. The contract is there to stop a second palette arriving by habit, not
# to stop someone who sets out to defeat it.

STYLESHEET_APIS = (
    "insertRule", "replaceSync", "adoptedStyleSheets", "CSSStyleSheet", "attributeStyleMap", "styleSheets",
    "cssText", "setProperty",
)
RUNS_TEXT_AS_CODE = (r"(?<![\w$.])eval\s*\(", r"\bnew\s+Function\b", r"\bdocument\s*\.\s*write(?:ln)?\s*\(", r"\.\s*animate\s*\(")


def script_sources(folder: Path) -> list[tuple[str, str]]:
    """Every piece of script in a UI folder: .js files, <script> elements and on*= handlers in pages."""
    found: list[tuple[str, str]] = []
    for path in sorted(folder.iterdir()):
        if path.suffix == ".js":
            found.append((path.name, path.read_text(encoding="utf-8")))
        elif path.suffix == ".html":
            text = path.read_text(encoding="utf-8")
            for number, block in enumerate(raw_text_elements(text, "script"), 1):
                if block.strip():
                    found.append((f"{path.name} <script> {number}", block))
            for handler, value, _ in attribute_values(text, r"on[a-z]+"):
                found.append((f"{path.name} {handler}=", value))
    return found


def injected_stylesheets(script: str) -> tuple[list[str], list[str]]:
    """(the CSS of every <style> element a script creates, what stops one of them being read).

    One shape can be read: `const x = ….createElement("style")`, then at most
    `x.id = …`, exactly one `x.textContent = `…`;` from a template with nothing
    interpolated, and `….appendChild(x)`. Any other use of the element is
    something this file cannot follow, and is reported.
    """
    css: list[str] = []
    unreadable: list[str] = []
    creations = re.findall(r"""createElement\(\s*(["'`])style\1\s*\)""", script)
    bound = re.findall(
        r"""(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*[\w$.?]*createElement\(\s*(["'`])style\2\s*\)""", script
    )
    if len(bound) != len(creations):
        unreadable.append("a <style> element is created without being bound to a name of its own")
    for name, _ in bound:
        templates: list[str] = []
        for use in re.finditer(rf"""(?<![\w$.\"'`-]){re.escape(name)}(?![\w$\"'`-])""", script):
            before = script[max(0, use.start() - 24):use.start()]
            after = script[use.end():]
            template = re.match(r"\s*\.\s*textContent\s*=\s*`([^`]*)`\s*;", after)
            if template:
                templates.append(template.group(1))
            elif re.search(r"(?:const|let|var)\s+$", before) and re.match(r"\s*=\s*[\w$.?]*createElement\(", after):
                continue
            elif re.match(r"\s*\.\s*id\s*=(?!=)", after):
                continue
            elif re.search(r"appendChild\(\s*$", before) and re.match(r"\s*\)", after):
                continue
            elif re.match(r"""\s*=\s*\\?["']""", after):
                continue  # style="…" in markup, which is read as CSS where the markup is read
            else:
                unreadable.append(f"the <style> element `{name}` is used in a way that cannot be followed: {after[:40]!r}")
        if len(templates) != 1:
            unreadable.append(f"the <style> element `{name}` is filled {len(templates)} times from a fixed template, not once")
        elif "${" in templates[0]:
            unreadable.append(f"the <style> element `{name}` is filled from a template with something interpolated")
        else:
            css.append(templates[0])
    return css, unreadable


def script_offences(script: str, allowed_style_properties: frozenset[str]) -> list[str]:
    """Every way a script reaches presentation outside the closed list."""
    offences: list[str] = []

    # 1. The style object: `.style.<a property on the list>` and nothing else.
    #    Not .style[…], not .style = …, not handing the object on, not a method.
    for match in re.finditer(r"(?:\?\.|\.)\s*style(?![\w$-])", script):
        after = script[match.end():match.end() + 60]
        member = re.match(r"\s*(?:\?\.|\.)\s*([A-Za-z_$][\w$]*)", after)
        if not member:
            offences.append(f"the style object is used some other way than .style.<property>: .style{after[:28]!r}")
        elif member.group(1) not in allowed_style_properties:
            offences.append(f".style.{member.group(1)} is not a property a script may touch")

    # 2. The names of attributes that carry style or colour, as a string or as
    #    a key: setAttribute("fill", …), element["style"], {fill: …}, el("style").
    injected, unreadable = injected_stylesheets(script)
    offences += unreadable
    literals = re.findall(r"""(["'`])(""" + "|".join(PRESENTATION_ATTRIBUTES) + r""")\1""", script)
    for _, word in literals:
        if word != "style":
            offences.append(f'the attribute name "{word}" appears as a string')
    if sum(1 for _, word in literals if word == "style") > len(injected):
        offences.append('"style" appears as a string outside a <style> element that is read as CSS')
    code = script
    for css in injected + raw_text_elements(script, "style"):
        code = code.replace(css, " ")
    for _, value, quoted in attribute_values(code, ("style",)):
        if quoted:
            code = code.replace(value, " ")
    for match in re.finditer(r"(?<![\w$.-])(style|fill|stroke|color|bgcolor)\s*:(?!:)", code):
        offences.append(f"`{match.group(1)}:` is a key or a label named like an attribute that carries style or colour")

    # 3. Stylesheets made or changed from script, and text run as code.
    for api in STYLESHEET_APIS:
        if re.search(rf"(?<![\w$]){re.escape(api)}(?![\w$])", script):
            offences.append(f"{api} is not something a script here may use")
    for pattern in RUNS_TEXT_AS_CODE:
        if re.search(pattern, script):
            offences.append(f"a script matches /{pattern}/")

    # 4. Markup a script builds is read as CSS, so its style and colour
    #    attributes have to be fixed text: nothing interpolated, nothing joined,
    #    whether the value is quoted in the markup or not.
    for name, value, quoted in attribute_values(script, PRESENTATION_ATTRIBUTES):
        joined = quoted and re.search(r"""["'`]\s*\+|\+\s*["'`]|^\s*\+|\+\s*$""", value)
        if "${" in value or joined:
            offences.append(f"{name}=… in markup is put together at run time: {value[:40]!r}")
    return offences


def loaded_from_elsewhere(folder: Path, mount: str) -> list[str]:
    """Stylesheets, scripts and pages that are used without being files in this folder.

    The contract reads the files in the folder. What comes from anywhere else
    is not read, so it may not be loaded.
    """
    def local(reference: str) -> bool:
        return reference.startswith(mount) and "/" not in reference[len(mount):] and (folder / reference[len(mount):]).is_file()

    found: list[str] = []
    for path in sorted(folder.iterdir()):
        if path.suffix not in {".html", ".css", ".js"}:
            continue
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".html":
            for tag in re.findall(r"<script\b[^>]*>", text, flags=re.IGNORECASE):
                sources = [value for _, value, _ in attribute_values(tag, ("src",))]
                if re.search(r"(?<![\w-])src\b", tag, flags=re.IGNORECASE) and not (sources and all(map(local, sources))):
                    found.append(f"{path.name}: {tag}")
            for tag in re.findall(r"<link\b[^>]*>", text, flags=re.IGNORECASE):
                targets = [value for _, value, _ in attribute_values(tag, ("href",))]
                styles = re.search(r"""stylesheet|(?<![\w-])as\s*=\s*["']?style""", tag, flags=re.IGNORECASE)
                if styles and not (targets and all(map(local, targets))):
                    found.append(f"{path.name}: {tag}")
            if re.search(r"<base\b", text, flags=re.IGNORECASE):
                found.append(f"{path.name}: <base> moves every address on the page")
        if path.suffix in {".html", ".js"} and re.search(r"(?<![\w$-])srcdoc\b", text, flags=re.IGNORECASE):
            found.append(f"{path.name}: srcdoc holds a page that is not read")
        if re.search(r"@import\b", css_without_comments(text) if path.suffix == ".css" else text):
            found.append(f"{path.name}: @import")
        if path.suffix in {".html", ".js"}:
            for match in re.finditer(r"(?<![\w$.])import\s*\(([^)]*)\)", text):
                literal = re.fullmatch(r"""\s*(["'])(.*?)\1\s*""", match.group(1))
                if not (literal and local(literal.group(2))):
                    found.append(f"{path.name}: import({match.group(1).strip()[:50]})")
            for match in re.finditer(r"""(?m)^\s*import\s+(?:[^"'`;]*?\sfrom\s+)?(["'])(.*?)\1""", text):
                if not local(match.group(2)):
                    found.append(f"{path.name}: import from {match.group(2)!r}")
            if re.search(r"\bimportScripts\s*\(|\bnew\s+(?:Shared)?Worker\b", text):
                found.append(f"{path.name}: a worker loads script of its own")
    return found
# --- end of the shared helpers ------------------------------------------------


def _css_sources() -> list[tuple[str, list[tuple[str, list[tuple[str, str]]]]]]:
    """Every place CSS can come from in bodyrig/ui, as (where, rules).

    Stylesheets, <style> elements, style="" attributes in pages and in markup
    that JavaScript builds, SVG presentation attributes, and the <style>
    elements a script creates.
    """
    sources = []
    for path in sorted(UI.iterdir()):
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".css":
            sources.append((path.name, css_rules(text)))
        if path.suffix in {".html", ".js"}:
            sources += markup_css_sources(path.name, text)
    for where, script in script_sources(UI):
        for css in injected_stylesheets(script)[0]:
            sources.append((f"{where} injected <style>", css_rules(css)))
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


def test_scripts_do_not_set_a_brand_role() -> None:
    names = "|".join(re.escape(name) for name in sorted(BRAND_ROLES, key=len, reverse=True))
    for where, script in script_sources(UI):
        assert not re.search(rf"(?<![\w-])({names})(?![\w-])\s*[:,]", script), where
        assert not re.search(rf"""["'`]({names})["'`]""", script), where


# What a script may touch on an element's style object: geometry and layout.
# Nothing on this list can carry a colour, and nothing is on it that no script
# uses.
SCRIPT_STYLE_PROPERTIES = frozenset({
    "width", "display", "flexWrap", "gap", "marginTop", "marginLeft", "padding", "borderRadius",
    "fontWeight", "fontVariantNumeric",
})


def test_scripts_reach_presentation_only_through_the_closed_list() -> None:
    """Scripts move and size things; the colour of a state belongs to a class in a stylesheet.

    A list of the ways to set a colour from a script can always be got round by
    the way that is not on it: .style["backgroundColor"], a style object in a
    variable, Object.assign, an attribute set through a helper. So the list is
    of what a script may do, and it is short.
    """
    sources = script_sources(UI)
    offences = [
        f"{where}: {offence}" for where, script in sources for offence in script_offences(script, SCRIPT_STYLE_PROPERTIES)
    ]
    assert offences == []
    touched = {
        member
        for _, script in sources
        for member in re.findall(r"(?:\?\.|\.)\s*style\s*(?:\?\.|\.)\s*([A-Za-z_$][\w$]*)", script)
    }
    assert touched == SCRIPT_STYLE_PROPERTIES, "a property on the list that no script touches is a leftover"


def test_every_stylesheet_and_script_a_page_uses_is_a_file_in_this_folder() -> None:
    """The contract reads this folder. What is loaded from anywhere else is not read."""
    assert loaded_from_elsewhere(UI, "/ui/") == []


def test_the_one_injected_stylesheet_is_read() -> None:
    """personality_workspace.js styles the embedded frame; that CSS is held like any other."""
    injecting = {where: injected_stylesheets(script)[0] for where, script in script_sources(UI)}
    assert {where for where, css in injecting.items() if css} == {"personality_workspace.js"}
    assert any(where == "personality_workspace.js injected <style>" and rules for where, rules in _css_sources())


def test_hud_attention_states_stay_apart_at_rest() -> None:
    """Drift that has been seen and drift that has not are two states of one HUD signal.

    The pulse on the dot only runs where motion is allowed, so the two have to
    differ without it: in the role of the text, in the strength of the border,
    and in the glow. `has-new` comes last, so it wins where both classes are set.
    """
    hud = (UI / "person_hud.css").read_text(encoding="utf-8")
    rules = css_rules(hud)
    selectors = [selector for selector, _ in rules]
    seen_at = selectors.index(".person-hud-signal.attention.active")
    unseen_at = selectors.index(".person-hud-signal.attention.has-new")
    assert selectors.count(".person-hud-signal.attention.active") == 1
    assert selectors.count(".person-hud-signal.attention.has-new") == 1
    assert seen_at < unseen_at
    seen, unseen = dict(rules[seen_at][1]), dict(rules[unseen_at][1])
    assert seen["color"] == "var(--danger)"
    assert unseen["color"] == "var(--text)"
    assert seen["border-color"] == "rgba(201,107,93,.34)"
    assert unseen["border-color"] == "rgba(201,107,93,.58)"
    assert "box-shadow" in unseen and "box-shadow" not in seen
    # Unseen drift has the text colour of an ordinary active signal. What keeps
    # those two apart is the colour of the border and of the dot: danger, not gold.
    by_selector = {selector: dict(declarations) for selector, declarations in rules}
    assert by_selector[".person-hud-signal.active"]["border-color"] == "rgba(212,171,82,.28)"
    assert by_selector[".person-hud-signal.active .dot"]["background"] == "var(--accent)"
    assert by_selector[".person-hud-signal.attention.active .dot"]["background"] == "var(--danger)"
    assert (
        "@media(prefers-reduced-motion:no-preference){.person-hud-signal.attention.has-new .dot{animation:" in hud
    ), "the pulse is extra, and only where motion is allowed"


def test_matrix_save_states_keep_a_text_role_each() -> None:
    """Not saved, ready, saving and saved are four states of one line of text.

    Each has the role of its own dot, so no two of them read the same: the
    unsaved state inherits the text colour, ready is Signal, saved is ok and
    saving is Kaliv's warn.
    """
    rules = css_rules((UI / "personality_matrix.css").read_text(encoding="utf-8"))
    by_selector: dict[str, dict[str, str]] = {}
    for selector, declarations in rules:
        assert selector not in by_selector or not selector.startswith(".matrix-save-state"), selector
        by_selector[selector] = dict(declarations)
    assert "color" not in by_selector[".matrix-save-state"]
    text = {state: by_selector[f'.matrix-save-state[data-state="{state}"]']["color"] for state in ("ready", "saved", "saving")}
    dots = {
        state: by_selector[f'.matrix-save-state[data-state="{state}"]::before']["background"].upper()
        for state in ("ready", "saved", "saving")
    }
    assert text == {"ready": "var(--signal-light)", "saved": "var(--ok)", "saving": "#a08050"}
    assert dots == {"ready": "#48C7FF", "saved": "#77836D", "saving": "#A08050"}
    assert by_selector[".matrix-save-state::before"]["background"].upper() == "#857A6C"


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
