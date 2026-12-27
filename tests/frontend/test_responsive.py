"""Tests for the phone-width layout (400px).

400px viewport — no horizontal scroll on any tab, the modal is full-screen, the
FAB is visible.
"""

import re

import pytest
from playwright.sync_api import expect

from tests.frontend.conftest import CURRENCY_ID, TAB_PARAMS, TABS

PHONE_VIEWPORT = {"width": 400, "height": 800}
FITS_VIEWPORT_JS = "document.documentElement.scrollWidth <= document.documentElement.clientWidth"


@pytest.fixture
def phone_page(page):
    """Return the page with a 400x800 viewport, set before any navigation."""
    page.set_viewport_size(PHONE_VIEWPORT)
    return page


@pytest.fixture
def phone_items_page(phone_page, open_trip):
    """Return the trip loaded on the Items tab at phone width."""
    return open_trip()


@pytest.mark.parametrize("tab", TAB_PARAMS)
def test_no_horizontal_scroll_on_any_tab(phone_page, open_trip, tab):
    """Each tab fits within a 400px viewport on a cold load, with no horizontal overflow."""
    open_trip(TABS[tab][0])

    assert phone_page.evaluate(FITS_VIEWPORT_JS)


def test_fab_is_visible_at_phone_width(phone_items_page):
    """The floating add button shows at 400px, where the header 'Expense' button hides."""
    expect(phone_items_page.locator(".fab")).to_be_visible()
    expect(phone_items_page.get_by_role("button", name="Expense", exact=True)).to_be_hidden()


def test_fab_carries_an_accessible_name(phone_items_page):
    """The FAB names itself for a screen reader by what it adds."""
    expect(phone_items_page.get_by_role("button", name="Add expense")).to_be_visible()


def test_tabs_stay_on_one_row_with_the_current_one_in_view(phone_page, open_trip):
    """The tab row scrolls sideways instead of wrapping, and brings the last tab into view."""
    open_trip("setup")

    tops = phone_page.locator(".trip-tabs .nav-link").evaluate_all(
        "links => links.map(link => link.getBoundingClientRect().top)"
    )
    assert len(set(tops)) == 1
    expect(phone_page.locator(".nav-link.active")).to_be_in_viewport(ratio=0.95)


def test_currency_pills_stick_below_the_tabs(phone_page, open_trip):
    """Scrolled down, the pill row sits right under the tab row, neither covering the other."""
    open_trip("balances")
    phone_page.locator(f"#cur-{CURRENCY_ID['DKK']}").scroll_into_view_if_needed()
    phone_page.mouse.wheel(0, 600)

    pills = phone_page.locator(".side-nav-mobile")
    expect(pills).to_be_in_viewport(ratio=0.95)
    tabs = phone_page.locator("nav.sticky-top").bounding_box()
    assert tabs["y"] == 0
    assert abs(pills.bounding_box()["y"] - tabs["height"]) <= 1


def test_map_filters_start_folded(phone_page, open_trip):
    """At phone width the map opens with its filters folded, leaving it the page."""
    open_trip("map")

    expect(phone_page.get_by_placeholder("filter by name or label")).to_be_hidden()


def test_modal_is_full_screen_at_phone_width(phone_items_page):
    """The item modal picks up modal-fullscreen-sm-down and spans the whole 400px viewport."""
    phone_items_page.locator(".fab").click()
    phone_items_page.locator(".modal.show").wait_for()

    dialog = phone_items_page.locator(".modal-dialog")
    expect(dialog).to_have_class(re.compile(r"\bmodal-fullscreen-sm-down\b"))
    assert dialog.bounding_box()["width"] >= 399
