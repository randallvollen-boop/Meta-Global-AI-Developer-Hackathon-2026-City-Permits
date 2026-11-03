"""Per-area stylesheets: prefix scoping, the insight.css move, and the head links."""
# REQUIRES: W0-1

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "src" / "acme_city" / "static"
APP_CSS = "./src/acme_city/static/app.css"

sys.path.insert(0, str(ROOT / "tests" / "integration"))
from insight_support import ADMIN, build_environment  # noqa: E402

from acme_city.app import create_app  # noqa: E402
from acme_city.ui.router import router as ui_router  # noqa: E402

PREFIXES = {
    "steward.css": (".stw-", "body[data-screen="),
    "steward-auto.css": (".stwa-",),
    "admin-a.css": (".adm-",),
    "admin-b.css": (".admin-b",),
    "operator.css": (".opr-", "body[data-screen="),
    "nav-more.css": (".nav-more",),
    "demo-video.css": (".demo-video",),
    "guide.css": (".guide-",),
    "city-community.css": (".community-page", ".community-record-page"),
}

#: The selectors the staff frame (slice S1) removed on purpose: the demo
#: banner, the side foot and the build label that stood in it.
STAFF_FRAME_REMOVED = (".demo-banner", ".side-foot", ".mock-tag")

#: The selectors the panel of the last action (slice G15) removed on purpose:
#: the rule for the empty box of the frame, which the panel replaced.
LAST_ACTION_PANEL_REMOVED = (".feedback-empty",)

#: The selectors the staff frame (slice S1) added on purpose: the disclosure
#: that holds the detail list of the last action.
STAFF_FRAME_ADDED = (
    ".feedback-more",
    ".feedback-more > summary",
    ".feedback-more > summary:hover",
)

#: The selectors the persona menu (slice S4) added on purpose: the chip in the
#: top bar and the list of personas that opens under it.
#: The agents' Incoming list (slice D4) added these on purpose.
AGENT_INBOX_ADDED = (
    ".agent-inbox .card-b > .lock",
    ".agent-inbox .action-form",
)

PERSONA_MENU_ADDED = (
    ".account-trigger::after",
    ".account-switch-label",
    ".account-personas",
    ".account-personas form",
    ".account-persona",
    ".account-persona span",
    ".account-persona:hover",
    '.account-persona[aria-current="true"]',
    ".account-persona:focus-visible",
    ".top:has(.account-menu[open])",
)

#: The selectors the step graph of the agents (slice P1) added on purpose:
#: the columns of cards, the states of a card and the line that names a run.
AGENT_DAG_ADDED = (
    ".agent-progress",
    ".agent-progress-status",
    ".agent-dag",
    ".agent-dag-col",
    ".agent-dag-node .agent-dag-label",
    ".agent-dag-state",
    ".agent-dag-note",
    ".agent-dag .rnode::after",
    ".agent-dag-arrow",
    ".agent-dag-legend",
    ".agent-dag-dot",
    ".agent-dag-node.ok .agent-dag-state",
    ".agent-dag-node.warn",
    ".agent-dag-node.warn .st",
    ".agent-dag-node.warn .agent-dag-state",
    ".agent-dag-node.block",
    ".agent-dag-node.block .st",
    ".agent-dag-node.block .agent-dag-state",
    ".agent-dag-node.idle",
    ".agent-dag-node.idle .st",
    ".agent-dag-node.idle .agent-dag-state",
    ".agent-dag-node.pending .agent-dag-state",
    ".agent-dag-node.running .agent-dag-state",
    ".agent-dag-node.running .st svg",
    ".agent-dag-node.running .st::after",
)


#: The reviewer screens (R1-R3) dropped the sticky right rail on purpose; the
#: workspace is one column now (".ws" lost its narrow-screen rule).  No selector was added.
REVIEWER_SLIM_REMOVED = (".rail > *", ".rail", ".ws")
REVIEWER_SLIM_ADDED: tuple[str, ...] = ()

#: The landing (slice L1) rewrote the persona cards on purpose: the visible
#: "Who / What they do / Try first" labels are gone (the sentences are now the
#: hover text and the accessible description of the card), the grid gained the
#: row of five, and the landing gained the line under the heading, the guide
#: links and the video title card.
LANDING_REMOVED = (".persona-k", ".persona-cards")
LANDING_ADDED = (
    ".landing-line",
    ".landing-links",
    ".persona-cards",
    ".video-title-summary",
    ".video-title-summary:hover",
    ".video-title-summary:focus-visible",
    ".video-title-text",
    ".video-title-note",
)

#: The theme of the frames (slice T3) changed on purpose: the setting of the
#: device is never followed, so the dark tokens apply only under
#: [data-theme="dark"], and the chip of the persona carries the role and the
#: other entries of its menu.
THEME_REMOVED = (
    ':root:not([data-theme="light"])',
    ".account-dept",
)
THEME_ADDED = (
    ".account-extras",
    ".account-action",
    ".account-action:hover",
    ".account-action:focus-visible",
    ".account-action-state",
)

#: The persona pill (2026-11-02) is one line on purpose: the dot and the role
#: stand together, centred, and the name of the person moved into the menu,
#: on the first line above its items.  The rules of the two-line chip are gone
#: and the line of the name in the menu is new.
PILL_ONE_LINE_REMOVED = (
    ".account-text",
    ".account-sub",
)
PILL_ONE_LINE_ADDED = (
    ".account-person",
)

#: The design lane (2026-11-02) changed these selectors on purpose: a
#: control that cannot be used now carries a fill and an ink of its own
#: (the disabled button of every kind), and the landing takes the card
#: look off itself, so the persona cards are the one card level of the
#: page.  No selector was removed.
DESIGN_FIX_REMOVED: tuple[str, ...] = ()
DESIGN_FIX_ADDED = (
    ".btn.primary[disabled]",
    ".btn.muse[disabled]",
    ".btn.ghost[disabled]",
    ".landing",
)

#: The design lane of 2026-11-02 (the second round) changed these selectors
#: on purpose: the persona card shows one line about the job, and the column
#: that holds a status pill is as wide as the pill needs, so the word never
#: breaks.  The rules of the pill, the badge and the ops badge changed their
#: box, not their name.  No selector was removed.
DESIGN_FIX_2_ADDED = (
    ".persona-line",
    "td:has(> .pill)",
    "td:has(> .badge)",
    "td:has(> .ops-badge)",
)

#: Two later branches added these on purpose and the merge keeps both: the
#: result list of the Checks page (slice checks-outcome) and the collapsible
#: sections of the permit workspace (slice G14).  No selector was removed.
MERGED_BRANCHES_ADDED = (
    ".checks-outcome",
    ".checks-result-list",
    ".checks-result-list li",
    ".checks-last-run",
    ".checks-next",
    ".ws-section",
    ".ws-section > summary",
    ".ws-section > summary::-webkit-details-marker",
    ".ws-section > summary::marker",
    ".ws-section > summary::before",
    ".ws-section[open] > summary::before",
    ".ws-section > summary h2",
    ".ws-section > summary:focus-visible",
    ".ws-section-body",
)

#: The landing (2026-11-03) made the persona selector compact on purpose:
#: the icon of a persona stands beside its name, the cards are smaller and
#: the rules that change the sizes are scoped to the landing screen, so
#: every other page of the frame keeps the sizes it had.  No selector was
#: removed.
LANDING_COMPACT_ADDED = (
    ".persona-head",
    'body[data-screen="select"] main',
    'body[data-screen="select"] .landing',
    'body[data-screen="select"] .guide-path-cards',
    'body[data-screen="select"] .card-b',
    'body[data-screen="select"] #select-heading',
    'body[data-screen="select"] #landing-paths-heading',
    'body[data-screen="select"] .guide-path-list',
    'body[data-screen="select"] .guide-path',
    'body[data-screen="select"] .guide-path-title',
    'body[data-screen="select"] .guide-path-line',
)


def _strip_comments(text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def _rules(text: str) -> list[str]:
    """Top-level rules (an at-rule counts as one), whitespace-normalised, in order."""
    text = _strip_comments(text)
    rules, depth, start = [], 0, 0
    for index, char in enumerate(text):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                rules.append(" ".join(text[start:index + 1].split()))
                start = index + 1
        elif char == ";" and depth == 0:
            rules.append(" ".join(text[start:index + 1].split()))
            start = index + 1
    assert depth == 0, "balanced braces"
    return rules


def _selectors(text: str) -> list[str]:
    found: list[str] = []
    for rule in _rules(text):
        head, _, body = rule.partition("{")
        if head.strip().startswith("@"):
            if head.strip().startswith(("@media", "@supports")):
                found.extend(_selectors(body.rsplit("}", 1)[0]))
            continue
        found.extend(part.strip() for part in head.split(","))
    return found


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout


def _old_app_css() -> str:
    """app.css as it was just before the insight block moved out."""
    # Before the move is committed the old file is HEAD; afterwards it is the parent of the removal.
    head = _git("show", f"HEAD:{APP_CSS}")
    if ".insight-shade-0" in head:
        return head
    movers = _git("log", "-1", "--format=%H", "-S.insight-shade-0", "--", APP_CSS).split()
    if not movers:
        pytest.skip("the insight move is not in this checkout's history")
    return _git("show", f"{movers[0]}^:{APP_CSS}")


def _old_insight_block(old: str) -> str:
    lines = old.splitlines()
    start = next(i for i, line in enumerate(lines) if "Community permit insight" in line)
    end = next(i for i, line in enumerate(lines) if line.startswith(".insight-def"))
    return "\n".join(lines[start:end + 1])


@pytest.mark.parametrize("name", sorted(PREFIXES))
def test_each_area_file_only_uses_its_own_prefix(name) -> None:
    path = STATIC / name
    assert path.is_file()
    text = path.read_text(encoding="utf-8")
    assert text.lstrip().startswith("/*"), "header comment"
    for selector in _selectors(text):
        assert selector.startswith(PREFIXES[name]), f"{name}: {selector}"


def test_insight_css_keeps_the_old_selectors_in_order() -> None:
    new = (STATIC / "insight.css").read_text(encoding="utf-8")
    assert _selectors(new) == _selectors(_old_insight_block(_old_app_css()))


def test_app_css_plus_insight_css_keeps_the_old_selector_list() -> None:
    old = _selectors(_old_app_css())
    new = _selectors((STATIC / "app.css").read_text(encoding="utf-8"))
    insight = _selectors((STATIC / "insight.css").read_text(encoding="utf-8"))
    assert insight, "insight.css holds selectors"
    # The staff frame (slice S1) dropped the banner and the side foot and added
    # the rule for the "More details" disclosure.  Those selectors changed on
    # purpose and are compared apart; every other selector must still be
    # exactly what it was before the insight move.
    removed = (
        STAFF_FRAME_REMOVED
        + REVIEWER_SLIM_REMOVED
        + LANDING_REMOVED
        + THEME_REMOVED
        + PILL_ONE_LINE_REMOVED
        + DESIGN_FIX_REMOVED
        + LAST_ACTION_PANEL_REMOVED
    )
    added = (
        STAFF_FRAME_ADDED
        + PERSONA_MENU_ADDED
        + AGENT_INBOX_ADDED
        + AGENT_DAG_ADDED
        + REVIEWER_SLIM_ADDED
        + LANDING_ADDED
        + THEME_ADDED
        + PILL_ONE_LINE_ADDED
        + DESIGN_FIX_ADDED
        + DESIGN_FIX_2_ADDED
        + MERGED_BRANCHES_ADDED
        + LANDING_COMPACT_ADDED
    )
    old = [selector for selector in old if selector not in removed]
    new = [selector for selector in new if selector not in removed and selector not in added]
    # The block sat in one contiguous run: app.css before it, insight.css, then app.css after.
    first = old.index(insight[0])
    assert old == new[:first] + insight + new[first:]


def test_the_landing_grid_is_a_row_of_five_on_a_desktop() -> None:
    """The persona cards stand in one row of five on a wide screen."""
    text = (STATIC / "app.css").read_text(encoding="utf-8")
    assert ".persona-cards" in text
    assert "repeat(5, minmax(0, 1fr))" in text
    assert "repeat(2, minmax(0, 1fr))" in text


def test_base_and_city_layout_link_the_new_files_in_order() -> None:
    base = (ROOT / "src/acme_city/templates/base.html").read_text(encoding="utf-8")
    links = re.findall(r'href="/ui/static/([\w-]+\.css)"', base)
    assert links[links.index("reviewer.css") + 1:] == [
        "insight.css", "nav-more.css", "steward.css", "steward-auto.css",
        "admin-a.css", "admin-b.css", "operator.css", "demo-video.css", "guide.css",
    ]
    assert base.index("{% block extra_css %}") > base.index("operator.css")
    assert base.index("{% block extra_js %}") < base.index("</body>")
    city = (ROOT / "src/acme_city/templates/city/layout.html").read_text(encoding="utf-8")
    links = re.findall(r'href="/ui/static/([\w-]+\.css)"', city)
    assert links == [
        "app.css", "city.css", "ui-patterns.css",
        "insight.css", "city-community.css",
    ]
    assert city.index("{% block page_css %}") > city.index("city-community.css")


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    settings = build_environment(tmp_path_factory.mktemp("sheets"), synthetic=True, name="s.db")
    app = create_app(settings)
    app.include_router(ui_router)
    with TestClient(app) as test_client:
        yield test_client


def test_pages_link_insight_css(client) -> None:
    assert client.post("/api/session/select", json={"actor_id": ADMIN}).status_code == 200
    staff = client.get("/insight/city")
    link = re.search(r'<a href="(/city/community/permit/[^"]+)"', staff.text)
    assert link
    for path in ("/city/community", link.group(1), "/insight/city", "/queue"):
        response = client.get(path)
        assert response.status_code == 200, path
        assert "/ui/static/insight.css" in response.text, path
