"""Tests for components/ItemModal.js: new vs. edit mode, save, delete.

Open modal, type amount+name, pick payer,
Save -> the POST body is asserted whole, the mock answers 201, the
re-read GET /items returns the item and the row appears; a row's Edit button -> edit mode,
clicking the row itself opens nothing,
prefilled, header amber; PATCH sends the built body; Delete removes it; "Save &
add another" keeps the modal open, clears name and amount, and holds date, payer
and currency; closing a modal with unsaved edits asks first.
"""

import pytest
from playwright.sync_api import expect

from tests.frontend.conftest import expand_split, open_details


def type_a_name(modal):
    """Type into the name field."""
    modal.locator('input[name="name"]').fill("Taxi")


def pick_shares(modal):
    """Switch the split mode, a button that fires no input event."""
    expand_split(modal)
    modal.get_by_role("button", name="Shares", exact=True).click()


def fill_a_transfer(modal):
    """Switch to a transfer and type its first amount."""
    modal.get_by_role("button", name="Transfer", exact=True).click()
    modal.locator('input[inputmode="decimal"]').first.fill("50")


@pytest.fixture
def dialogs(page):
    """Dismiss every native dialog; return their messages, growing live."""
    messages = []

    def dismiss(dialog):
        messages.append(dialog.message)
        dialog.dismiss()

    page.on("dialog", dismiss)
    return messages


def test_save_posts_the_built_body_and_the_row_appears(items_page, new_item_modal, count_requests):
    """Saving posts one full body, city trimmed, wallet following the payer; the row appears."""
    new_item_modal.locator('input[name="name"]').fill("Sushi night")
    new_item_modal.locator('input[name="amount"]').fill("5000")
    open_details(new_item_modal)
    new_item_modal.locator('input[name="city"]').fill("  Bangkok  ")
    expect(new_item_modal.locator('select[name="wallet_id"]')).to_have_value("1")
    new_item_modal.locator('label[for="pay-2"]').click()
    posted = count_requests("*/items", method="POST")

    new_item_modal.get_by_role("button", name="Save", exact=True).click()

    new_item_modal.wait_for(state="hidden")
    assert len(posted) == 1
    body = posted[0].post_data_json
    assert body == {
        "name": "Sushi night",
        "amount": "5000",
        "currency_id": 1,
        "payer_id": 2,
        "wallet_id": 2,
        "country_id": 1,
        "stay_id": None,
        "occurred_at": body["occurred_at"],
        "occurred_tz": "Atlantic/Reykjavik",
        "labels": [],
        "city": "Bangkok",
        "map_url": None,
        "lat": None,
        "lon": None,
        "split_mode": "equal",
        "shares": [{"person_id": 1}, {"person_id": 2}, {"person_id": 3}, {"person_id": 4}],
    }
    expect(items_page.locator(".item-row", has_text="Sushi night")).to_contain_text("Bangkok")


def test_edit_mode_shows_amber_header_and_delete(open_edit_modal):
    """Editing ambers the header, titles it "Editing expense", offers Delete, hides Transfer."""
    modal = open_edit_modal("Dinner at Messinn")

    expect(modal.locator(".modal-header.bg-warning-subtle")).to_have_count(1)
    expect(modal.get_by_role("heading", name="Editing expense")).to_be_visible()
    expect(modal.get_by_role("button", name="Delete")).to_be_visible()
    expect(modal.get_by_role("button", name="Transfer")).to_have_count(0)


@pytest.mark.parametrize(
    ("row_selector", "body"),
    [
        pytest.param(".item-row:has-text('Dinner at Messinn')", ".item-name", id="expense"),
        pytest.param(".transfer-row:has-text('20,000 ISK')", "small", id="transfer"),
    ],
)
def test_clicking_a_row_body_opens_nothing(items_page, row_selector, body):
    """Clicking an expense's or a transfer's text no longer opens the edit modal."""
    items_page.locator(row_selector).locator(body).first.click()

    expect(items_page.locator(".modal.show")).to_have_count(0)


def test_transfer_edit_button_opens_the_transfer_in_edit_mode(items_page):
    """A transfer row's Edit button opens the modal titled "Editing transfer"."""
    row = items_page.locator(".transfer-row", has_text="20,000 ISK")

    row.get_by_role("button", name="Edit").click()

    expect(items_page.get_by_role("heading", name="Editing transfer")).to_be_visible()


@pytest.mark.parametrize(
    ("item_name", "selector", "js_property", "expected"),
    [
        pytest.param(
            "Dinner at Messinn", 'input[name="name"]', "value", "Dinner at Messinn", id="equal-name"
        ),
        pytest.param(
            "Dinner at Messinn", 'input[name="amount"]', "value", "18400", id="equal-amount"
        ),
        pytest.param("Dinner at Messinn", "#pay-1", "checked", True, id="equal-radio"),
        pytest.param(
            "Dinner at Messinn", 'input[name="city"]', "value", "Reykjavík", id="equal-city"
        ),
        pytest.param(
            "Dinner at Messinn", 'select[name="wallet_id"]', "value", "5", id="own-wallet"
        ),
        pytest.param(
            "Guesthouse Vík, 2 nights",
            'button:text-is("Shares")',
            "className",
            "btn btn-primary",
            id="shares-radio",
        ),
        pytest.param(
            "Guesthouse Vík, 2 nights",
            "li:has(#split-4) input.num",
            "value",
            "0.5",
            id="shares-weight",
        ),
    ],
)
def test_edit_prefills_the_saved_item(open_edit_modal, item_name, selector, js_property, expected):
    """Opening a row for edit fills each field, wallet, split mode and weight included, as saved."""
    modal = open_edit_modal(item_name)
    expand_split(modal)

    expect(modal.locator(selector)).to_have_js_property(js_property, expected)


def test_patch_sends_the_built_body_on_save(open_edit_modal, count_requests):
    """Editing and saving sends one PATCH to that item's endpoint carrying the whole built body."""
    modal = open_edit_modal("Dinner at Messinn")
    modal.locator('input[name="name"]').fill("Dinner at Messinn (renamed)")
    patched = count_requests("*/items/42", method="PATCH")

    modal.get_by_role("button", name="Save", exact=True).click()

    modal.wait_for(state="hidden")
    assert len(patched) == 1
    body = patched[0].post_data_json
    assert body == {
        "name": "Dinner at Messinn (renamed)",
        "amount": "18400",
        "currency_id": 1,
        "payer_id": 1,
        "wallet_id": 5,
        "country_id": 1,
        "stay_id": None,
        "occurred_at": "2026-09-14T19:30",
        "occurred_tz": "Atlantic/Reykjavik",
        "labels": ["food", "restaurant"],
        "city": "Reykjavík",
        "map_url": "https://maps.example.test/messinn",
        "lat": "64.14930",
        "lon": "-21.94030",
        "split_mode": "equal",
        "shares": [{"person_id": 1}, {"person_id": 2}, {"person_id": 3}, {"person_id": 4}],
    }


def test_delete_removes_the_row_after_confirm(items_page, open_edit_modal, count_requests):
    """Delete asks for confirmation, sends one DELETE, and the re-read list drops the row."""
    items_page.on("dialog", lambda dialog: dialog.accept())
    modal = open_edit_modal("Dinner at Messinn")
    deleted = count_requests("*/items/42", method="DELETE")

    modal.get_by_role("button", name="Delete").click()

    modal.wait_for(state="hidden")
    assert len(deleted) == 1
    expect(items_page.get_by_text("Dinner at Messinn")).to_have_count(0)


def test_delete_dismissed_keeps_the_modal_and_sends_nothing(
    items_page, open_edit_modal, count_requests
):
    """Dismissing the confirmation leaves the modal open, the row in place and sends no DELETE."""
    items_page.once("dialog", lambda dialog: dialog.dismiss())
    modal = open_edit_modal("Dinner at Messinn")
    deleted = count_requests("*/items/42", method="DELETE")

    modal.get_by_role("button", name="Delete").click()

    expect(modal).to_be_visible()
    assert deleted == []


def test_save_and_add_another_keeps_modal_open_and_resets_only_name_and_amount(
    new_item_modal, count_requests
):
    """'Save & add another' posts once, says so, and is ready at the amount with the payer kept."""
    new_item_modal.locator('input[name="name"]').fill("Coffee")
    new_item_modal.locator('input[name="amount"]').fill("500")
    new_item_modal.locator('label[for="pay-3"]').click()
    posted = count_requests("*/items", method="POST")

    new_item_modal.get_by_role("button", name="Save & add another").click()

    expect(new_item_modal.locator('input[name="name"]')).to_have_value("")
    assert len(posted) == 1
    expect(new_item_modal).to_have_count(1)
    expect(new_item_modal.locator('input[name="amount"]')).to_have_value("")
    expect(new_item_modal.locator("#pay-3")).to_be_checked()
    expect(new_item_modal.locator('input[name="amount"]')).to_be_focused()
    expect(new_item_modal.get_by_role("status")).to_have_text("Coffee saved.")


# ---- Closing with unsaved edits ------------------------------------------------


@pytest.mark.parametrize(
    "edit",
    [
        pytest.param(type_a_name, id="typed-name"),
        pytest.param(pick_shares, id="split-mode"),
        pytest.param(fill_a_transfer, id="transfer"),
    ],
)
def test_closing_an_edited_modal_asks_and_a_refusal_keeps_it(new_item_modal, dialogs, edit):
    """A backdrop click on an edited form asks once; declining leaves the form open."""
    edit(new_item_modal)

    new_item_modal.click(position={"x": 5, "y": 5})

    expect(new_item_modal).to_be_visible()
    assert dialogs == ["Close without saving? What you entered will be lost."]


def test_confirming_the_discard_closes_the_modal(page, new_item_modal):
    """Accepting the question closes the edited form."""
    page.once("dialog", lambda dialog: dialog.accept())
    type_a_name(new_item_modal)

    new_item_modal.click(position={"x": 5, "y": 5})

    expect(page.locator(".modal")).to_have_count(0)


def test_closing_an_untouched_modal_asks_nothing(page, new_item_modal, dialogs):
    """A form nobody edited closes on a backdrop click without a question."""
    new_item_modal.click(position={"x": 5, "y": 5})

    expect(page.locator(".modal")).to_have_count(0)
    assert dialogs == []


def test_saving_an_edited_modal_asks_nothing(page, new_item_modal, dialogs):
    """A successful save closes the form it was typed into without the discard question."""
    type_a_name(new_item_modal)
    new_item_modal.locator('input[name="amount"]').fill("500")

    new_item_modal.get_by_role("button", name="Save", exact=True).click()

    expect(page.locator(".modal")).to_have_count(0)
    assert dialogs == []


# ---- More details --------------------------------------------------------------


def test_new_expense_starts_at_the_amount_with_the_details_folded(new_item_modal):
    """A new expense puts the cursor in its amount; the defaulted rest is folded and summed up."""
    expect(new_item_modal.locator('input[name="amount"]')).to_be_focused()
    expect(new_item_modal.locator("#item-details")).to_be_hidden()
    expect(new_item_modal.locator('[data-bs-target="#item-details"]')).to_contain_text(
        "Card · Iceland"
    )


def test_editing_shows_the_details(open_edit_modal):
    """An edit opens with every field on show, since any of them may be what needs fixing."""
    modal = open_edit_modal("Dinner at Messinn")

    expect(modal.locator('input[name="city"]')).to_be_visible()


def test_a_refused_detail_unfolds_the_section_it_sits_in(new_item_modal, stub):
    """A 422 on a folded field opens *More details*, so its message is on screen."""
    refused = {
        "error": {
            "code": "validation_error",
            "params": {},
            "fields": {"map_url": {"code": "invalid_url", "params": {}}},
        }
    }
    stub("**/api/v1/trips/*/items", lambda request: (422, refused), method="POST")
    new_item_modal.locator('input[name="amount"]').fill("500")
    new_item_modal.locator('input[name="name"]').fill("Snacks")

    new_item_modal.get_by_role("button", name="Save", exact=True).click()

    expect(new_item_modal.locator("#item-details .invalid-feedback")).to_be_visible()


@pytest.fixture
def no_countries(fixture_data):
    """Leave the trip without a country, so the required country select has nothing to pick."""
    fixture_data["trip"]["trip"]["countries"] = []


def test_an_invalid_detail_unfolds_the_section_it_sits_in(no_countries, new_item_modal):
    """Save on a folded, empty required field opens *More details* and focuses that field."""
    new_item_modal.locator('input[name="amount"]').fill("500")
    new_item_modal.locator('input[name="name"]').fill("Snacks")

    new_item_modal.get_by_role("button", name="Save", exact=True).click()

    expect(new_item_modal.locator('select[name="country_id"]')).to_be_visible()
    expect(new_item_modal.locator('select[name="country_id"]')).to_be_focused()


# ---- Per-item time zone --------------------------------------------------------


def test_row_in_another_zone_shows_its_zone_beside_the_time(items_page):
    """A row whose zone differs from the trip's prints that zone and its own local time."""
    row = items_page.locator(".item-row", has_text="Layover lunch")

    expect(row).to_contain_text("14:40 Europe/Copenhagen")
    expect(items_page.locator(".item-row", has_text="Dinner at Messinn")).not_to_contain_text(
        "Atlantic/Reykjavik"
    )


def test_edit_preselects_the_rows_zone(open_edit_modal):
    """The zone picker opens on the zone the row was entered in, not the trip's."""
    modal = open_edit_modal("Layover lunch")

    expect(modal.locator("#item-zone")).to_have_value("Europe/Copenhagen")
    expect(modal.locator('input[type="datetime-local"]')).to_have_value("2026-09-12T14:40")


def test_new_entry_starts_in_the_trips_zone(new_item_modal):
    """With no zone picked before, a new entry starts in the trip's zone."""
    expect(new_item_modal.locator("#item-zone")).to_have_value("Atlantic/Reykjavik")


def test_new_entry_remembers_the_last_zone_picked(items_page, new_item_modal):
    """Saving in another zone makes the next new entry in this trip start there."""
    new_item_modal.locator('input[name="name"]').fill("Ramen")
    new_item_modal.locator('input[name="amount"]').fill("900")
    open_details(new_item_modal)
    new_item_modal.locator("#item-zone").fill("Asia/Tokyo")
    new_item_modal.get_by_role("button", name="Save", exact=True).click()
    new_item_modal.wait_for(state="hidden")

    items_page.get_by_role("button", name="Expense").click()

    expect(items_page.locator(".modal.show #item-zone")).to_have_value("Asia/Tokyo")


def test_changing_only_the_zone_sends_the_zone_alone(open_edit_modal, count_requests):
    """Picking another zone and leaving the time as it was keeps the instant: only the zone goes."""
    modal = open_edit_modal("Layover lunch")
    modal.locator("#item-zone").fill("Asia/Tokyo")
    patched = count_requests("*/items/38", method="PATCH")

    modal.get_by_role("button", name="Save", exact=True).click()

    modal.wait_for(state="hidden")
    body = patched[0].post_data_json
    assert body["occurred_tz"] == "Asia/Tokyo"
    assert "occurred_at" not in body


def test_changing_the_zone_and_the_time_sends_both(open_edit_modal, count_requests):
    """Typing the time as well as picking a zone sends the typed wall time with that zone."""
    modal = open_edit_modal("Layover lunch")
    modal.locator("#item-zone").fill("Asia/Tokyo")
    modal.locator('input[type="datetime-local"]').fill("2026-09-12T14:41")
    patched = count_requests("*/items/38", method="PATCH")

    modal.get_by_role("button", name="Save", exact=True).click()

    modal.wait_for(state="hidden")
    body = patched[0].post_data_json
    assert (body["occurred_at"], body["occurred_tz"]) == ("2026-09-12T14:41", "Asia/Tokyo")
