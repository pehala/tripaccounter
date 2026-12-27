"""Tests for fmt.js's money(), signed(), rate() and formatter caching, via page.evaluate.

Whole values show no fraction, typed values two, computed six-place values are
trimmed to two, negative and zero keep their shape, grouping follows the locale;
signed() puts + only on credits; rate() keeps six significant digits ungrouped so
parse() reads it back; the formatter cache returns one instance per locale.
"""

import re

import pytest


@pytest.mark.parametrize(
    ("value", "locale", "expected"),
    [
        pytest.param(18400, "en", "18,400", id="whole-no-fraction"),
        pytest.param(13.34, "en", "13.34", id="two-typed-decimals"),
        pytest.param(27428.571428, "en", "27,428.57", id="six-place-to-two"),
        pytest.param(-15603.571428, "en", "-15,603.57", id="negative"),
        pytest.param(0, "en", "0", id="zero"),
        pytest.param(18400.50, "en", "18,400.5", id="en-grouping"),
        pytest.param(18400.50, "cs", "18\u00a0400,5", id="cs-grouping"),
    ],
)
def test_money(js, value, locale, expected):
    """money() shows whole values bare, trims six-place values to two, groups per locale."""
    assert js("fmt.js", "money", value, locale) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        pytest.param(75710.714286, "+75,710.71", id="credit-plus"),
        pytest.param(-15603.571428, "-15,603.57", id="debit-no-plus"),
        pytest.param(0, "0", id="zero-no-plus"),
    ],
)
def test_signed_puts_plus_only_on_credits(js, value, expected):
    """signed() prefixes a credit with +, leaves a debit or zero alone."""
    assert js("fmt.js", "signed", value, "en") == expected


@pytest.mark.parametrize(
    ("value", "locale", "expected"),
    [
        pytest.param(0.007608695, "en", "0.0076087", id="small-six-significant"),
        pytest.param(131.4285801, "cs", "131,429", id="cs-decimal-comma"),
        pytest.param(17543.8596, "en", "17543.9", id="no-grouping"),
    ],
)
def test_rate(js, value, locale, expected):
    """rate() keeps six significant digits and never groups."""
    assert js("fmt.js", "rate", value, locale) == expected


def test_rate_reads_back_through_parse(js):
    """A rate formatted in cs parses back to the canonical decimal the rate form stores."""
    text = js("fmt.js", "rate", 0.007608695, "cs")

    assert js("fmt.js", "parse", text, "cs") == "0.0076087"


def test_formatter_cache_reuses_one_instance_per_locale(page, mockserver):
    """money() constructs one Intl.NumberFormat per distinct locale, not per call."""
    page.goto(f"{mockserver}/")

    construction_count = page.evaluate(
        """async () => {
            let calls = 0;
            const OriginalNumberFormat = Intl.NumberFormat;
            Intl.NumberFormat = function (...args) {
                calls += 1;
                return new OriginalNumberFormat(...args);
            };
            const { money } = await import('/js/fmt.js');
            money(1, 'en');
            money(2, 'en');
            money(3, 'en');
            money(4, 'cs');
            Intl.NumberFormat = OriginalNumberFormat;
            return calls;
        }"""
    )
    assert construction_count == 2


@pytest.mark.parametrize(
    ("name", "args", "expected"),
    [
        pytest.param("wallTime", ["2026-09-14T17:05:00"], "17:05", id="wall-time-is-its-digits"),
        pytest.param("wallClock", ["2026-09-14T17:05:00", "en"], "14 Sep, 17:05", id="wall-clock"),
        pytest.param("toInputValue", ["2026-09-14T17:05:00"], "2026-09-14T17:05", id="to-input"),
        pytest.param("toInputValue", [None], "", id="to-input-empty"),
        pytest.param("fromInputValue", ["2026-09-14T17:05"], "2026-09-14T17:05", id="from-input"),
        pytest.param("fromInputValue", [""], None, id="from-input-empty"),
        pytest.param("weekday", ["2026-09-14", "en"], "Mon", id="weekday"),
    ],
)
def test_wall_times_are_read_as_their_digits(js, name, args, expected):
    """A wall time prints and round-trips as the digits it carries, never through a zone."""
    assert js("fmt.js", name, *args) == expected


def test_a_day_reads_the_same_in_a_browser_west_of_utc(browser, mockserver):
    """A bare date formats as itself in Los Angeles: no shift to the evening before."""
    context = browser.new_context(timezone_id="America/Los_Angeles")
    page = context.new_page()
    page.goto(f"{mockserver}/")

    shown = page.evaluate(
        """async () => {
            const { date, weekday, dateRange } = await import('/js/fmt.js');
            return [
                weekday('2026-09-14', 'en'),
                date('2026-09-14', 'en'),
                dateRange('2026-09-12', '2026-09-21', 'en'),
            ];
        }"""
    )
    context.close()

    assert shown == ["Mon", "14 Sep", "12–21 Sep"]


@pytest.mark.parametrize(
    ("start", "end", "shown"),
    [
        pytest.param("2026-09-12", "2026-09-21", "12–21 Sep 2026", id="one-year"),
        pytest.param("2026-12-28", "2027-01-03", "28 Dec 2026 – 3 Jan 2027", id="across-new-year"),
        pytest.param(None, None, "", id="undated"),
    ],
)
def test_date_range_with_year(js, start, end, shown):
    """A range names its year once, or both years when it crosses New Year."""
    assert js("fmt.js", "dateRangeWithYear", start, end, "en") == shown


def test_now_in_a_zone_is_a_minute_precision_wall_time(js):
    """nowIn() answers the datetime-local shape, `YYYY-MM-DDTHH:mm`, for any zone."""
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d", js("fmt.js", "nowIn", "Asia/Tokyo"))
