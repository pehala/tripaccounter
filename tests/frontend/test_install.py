"""The settings menu's install item: the browser's own dialog, or directions to its menu.

Headless Chromium never offers installation, so the offer is a synthetic
`beforeinstallprompt` whose `prompt()` counts its calls.
"""

import pytest
from playwright.sync_api import expect

ITEM = "Install the app"
MANUAL = "Open the browser menu and choose “Install app” or “Add to Home screen”."

OFFER = """() => {
  window.promptCalls = 0;
  const offer = new Event('beforeinstallprompt', { cancelable: true });
  offer.prompt = () => { window.promptCalls += 1; };
  window.dispatchEvent(offer);
}"""


@pytest.fixture
def standalone(page):
    """Make the page believe it runs in the installed app's own window."""
    page.add_init_script(
        """const real = window.matchMedia.bind(window);
        window.matchMedia = (query) =>
          query === '(display-mode: standalone)' ? { matches: true } : real(query);"""
    )


def open_settings(page):
    """Open the settings menu and return the page."""
    page.get_by_role("button", name="Settings").click()
    return page


def test_install_item_opens_the_browsers_dialog(items_page):
    """An offer made while the menu was closed is kept, and the item opens its dialog."""
    items_page.evaluate(OFFER)

    open_settings(items_page).get_by_role("button", name=ITEM).click()

    assert items_page.evaluate("window.promptCalls") == 1
    expect(items_page.get_by_text(MANUAL)).to_have_count(0)


def test_install_item_without_an_offer_points_at_the_browser_menu(items_page):
    """A browser that offers nothing must not leave a dead item: the menu stays and says where."""
    open_settings(items_page).get_by_role("button", name=ITEM).click()

    expect(items_page.get_by_text(MANUAL)).to_be_visible()


def test_install_item_disappears_once_installed(items_page):
    """Installing from this page removes the item; there is nothing left to install."""
    open_settings(items_page)
    expect(items_page.get_by_role("button", name=ITEM)).to_be_visible()

    items_page.evaluate("window.dispatchEvent(new Event('appinstalled'))")

    expect(items_page.get_by_role("button", name=ITEM)).to_have_count(0)


def test_install_item_is_absent_inside_the_installed_app(standalone, items_page):
    """The app does not offer to install itself."""
    open_settings(items_page)

    expect(items_page.get_by_role("button", name="English")).to_be_visible()
    expect(items_page.get_by_role("button", name=ITEM)).to_have_count(0)
