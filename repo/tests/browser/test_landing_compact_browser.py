"""The landing is compact: the paths are reached without a long scroll.

The persona cards of the landing name a persona, say one line about the job
and offer the button that opens the app as that persona.  The cards are small
enough that a reader on a phone reaches the paths of the walkthrough without
scrolling past a screen of card.
"""

from __future__ import annotations

from conftest import BrowserServer, assert_no_horizontal_overflow

#: The offset of the "Pick a path" heading of the landing on a phone, measured
#: after the landing was made compact: 1029 pixels from the top of the page.
#: The bound is that measurement with fifteen per cent of room, so a later
#: change of the copy or of the type sizes does not break the test, but a
#: landing that grows again does.
PICK_A_PATH_BOUND = 1184


def test_the_paths_are_reached_without_a_long_scroll_on_a_phone(
    page, server: BrowserServer
) -> None:
    """A phone reaches "Pick a path" well above the bottom of the page."""
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{server.base_url}/select", wait_until="networkidle")
    heading = page.locator("#landing-paths-heading")
    assert heading.count() == 1
    top = heading.evaluate(
        "element => element.getBoundingClientRect().top + window.scrollY"
    )
    assert top <= PICK_A_PATH_BOUND, f"the paths start {top} pixels down the page"
    assert page.recorded_errors == []


def test_the_landing_scrolls_nowhere_sideways_on_a_phone(page, server: BrowserServer) -> None:
    """The compact landing is never wider than the phone that shows it."""
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(f"{server.base_url}/select", wait_until="networkidle")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert_no_horizontal_overflow(page)
    assert page.recorded_errors == []
