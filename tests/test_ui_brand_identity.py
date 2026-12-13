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
BRAND_ROLES = (
    "--bg", "--panel", "--panel-2", "--border", "--text", "--muted",
    "--accent", "--accent-2", "--ok", "--danger",
    "--ember", "--ember-fill", "--on-ember",
    "--signal", "--signal-light", "--signal-strong", "--signal-deep", "--signal-glow",
)
# The teal of the first Person Studio skin, as it was written in every form.
RETIRED_SKIN_ACCENT = re.compile(r"124\s*,\s*231\s*,\s*212|#7ce7d4|64\s*,\s*184\s*,\s*196|#40b8c4", re.IGNORECASE)


def _css_without_comments(path: Path) -> str:
    return re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)


def test_only_styles_css_declares_the_brand_roles() -> None:
    """A layer loaded after styles.css must not swap the palette under it.

    person_studio_futuristic.css did exactly that: it redeclared --bg, --text,
    --accent and seven more roles on :root, so Person Studio was teal while this
    file asserted the Kaliv roles in styles.css and stayed green.
    """
    offenders: list[str] = []
    for path in sorted(UI.glob("*.css")):
        if path.name == "styles.css":
            continue
        css = _css_without_comments(path)
        for role in BRAND_ROLES:
            if re.search(rf"(?<![\w-]){re.escape(role)}\s*:", css):
                offenders.append(f"{path.name} declares {role}")
    assert offenders == []


def test_person_studio_loads_the_brand_roles_first_and_the_skin_last() -> None:
    person = (UI / "person.html").read_text(encoding="utf-8")
    sheets = re.findall(r'<link rel="stylesheet" href="/ui/([^"]+)">', person)
    assert sheets[0] == "styles.css"
    assert sheets[-1] == "person_studio_futuristic.css"


def test_the_retired_skin_accent_is_gone_from_every_ui_file() -> None:
    offenders = [
        path.name
        for path in sorted(UI.iterdir())
        if path.suffix in {".css", ".html", ".js"}
        and RETIRED_SKIN_ACCENT.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []

