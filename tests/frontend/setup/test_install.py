"""The Setup tab's install link: the browser's own dialog, or directions to its menu.

Headless Chromium never offers installation, so the offer is a synthetic
`beforeinstallprompt` whose `prompt()` counts its calls.
"""

import pytest
from playwright.sync_api import expect

LINK = "Install the app"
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


def test_install_link_opens_the_browsers_dialog(items_page, open_tab):
    """An offer made while another tab was open is kept, and the link opens its dialog."""
    items_page.evaluate(OFFER)
    setup = open_tab("Setup")

    setup.get_by_role("link", name=LINK).click()

    assert setup.evaluate("window.promptCalls") == 1
    expect(setup.get_by_text(MANUAL)).to_have_count(0)


def test_install_link_without_an_offer_points_at_the_browser_menu(setup_page):
    """A browser that offers nothing must not leave a dead link: it says where to look."""
    setup_page.get_by_role("link", name=LINK).click()

    expect(setup_page.get_by_text(MANUAL)).to_be_visible()


def test_install_link_disappears_once_installed(setup_page):
    """Installing from this page removes the link; there is nothing left to install."""
    expect(setup_page.get_by_role("link", name=LINK)).to_be_visible()

    setup_page.evaluate("window.dispatchEvent(new Event('appinstalled'))")

    expect(setup_page.get_by_role("link", name=LINK)).to_have_count(0)


def test_install_link_is_absent_inside_the_installed_app(standalone, setup_page):
    """The app does not offer to install itself."""
    expect(setup_page.get_by_role("link", name=LINK)).to_have_count(0)
