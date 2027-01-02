"""The settings menu's install item: the dialog, directions to the browser's menu, or no item.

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


@pytest.fixture
def user_agent(page, request):
    """Make the page read the parametrized string as the browser's user agent."""
    page.add_init_script(
        f"Object.defineProperty(navigator, 'userAgent', {{ get: () => {request.param!r} }});"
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


@pytest.mark.parametrize(
    "user_agent",
    [
        pytest.param(
            "Mozilla/5.0 (Android 15; Mobile; rv:140.0) Gecko/140.0 Firefox/140.0",
            id="android-firefox",
        ),
        pytest.param(
            "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15"
            " (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
            id="iphone-safari",
        ),
        pytest.param(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15"
            " (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
            id="mac-safari",
        ),
    ],
    indirect=True,
)
def test_install_item_without_an_offer_points_at_the_browser_menu(user_agent, items_page):
    """A browser that installs from its own menu keeps the item, which says where."""
    open_settings(items_page).get_by_role("button", name=ITEM).click()

    expect(items_page.get_by_text(MANUAL)).to_be_visible()


def test_install_item_disappears_once_installed(items_page):
    """Installing from this page removes the item; there is nothing left to install."""
    items_page.evaluate(OFFER)
    open_settings(items_page)
    expect(items_page.get_by_role("button", name=ITEM)).to_be_visible()

    items_page.evaluate("window.dispatchEvent(new Event('appinstalled'))")

    expect(items_page.get_by_role("button", name=ITEM)).to_have_count(0)


@pytest.mark.parametrize(
    "user_agent",
    [
        pytest.param(
            "Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0",
            id="linux-firefox",
        ),
        pytest.param(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:140.0) Gecko/20100101 Firefox/140.0",
            id="mac-firefox",
        ),
    ],
    indirect=True,
)
def test_install_item_is_absent_where_the_app_cannot_be_installed(user_agent, items_page):
    """A desktop browser that makes no offer and has no install menu shows no item."""
    open_settings(items_page)

    expect(items_page.get_by_role("button", name="English")).to_be_visible()
    expect(items_page.get_by_role("button", name=ITEM)).to_have_count(0)


def test_install_item_is_absent_inside_the_installed_app(standalone, items_page):
    """The app does not offer to install itself."""
    open_settings(items_page)

    expect(items_page.get_by_role("button", name="English")).to_be_visible()
    expect(items_page.get_by_role("button", name=ITEM)).to_have_count(0)
