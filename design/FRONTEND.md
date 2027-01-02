# Frontend Architecture — `static/`

**Owns**: everything under `static/`, plus `tests/frontend/mockapi.py` and
`tools/check_i18n.py`.

**Owns nothing under `app/`.** The API hands over **data, not presentation** — plain
numbers — and every bit of formatting is frontend work: digit grouping, the decimal
separator, the currency symbol, the `+` on a credit, the dash for a person left out,
and the split phrase ("equally, 4 ways", "shares 1·1·1·0.5").

---

## 1. Stack

Preact + htm as ES modules through an import map. No build step, no Node, no npm.
Pinned versions with SRI hashes. Page width is Bootstrap's `.container` at its own
breakpoints, with no cap of ours on top. Leaflet joins them on the map tab alone, imported
dynamically when that tab mounts so no other page pays for it — a dynamic import takes
no `integrity` attribute, so its hash sits in the import map's own `integrity` block.
Chart.js joins the same way on the statistics page's chart view alone — its ESM build
plus its one chunk and `@kurkle/color`, all three hashed in that block. Bootstrap 5 CSS plus `bootstrap.bundle.min.js` for
the modal and tabs — Preact renders the markup, Bootstrap animates it. Bootstrap
Icons for glyphs. Roughly 500 lines of own JS.

**Localized from the first commit.** Two catalogs, `en` (the source of truth) and
`cs`; a third is one file plus one line. No i18n library: `t()` is about 40 lines over
`Intl.PluralRules`, `Intl.NumberFormat` and `Intl.DateTimeFormat`, which already do
the hard parts for every locale.

## 2. Layout

```
static/
├── index.html            <head>, pinned CDN tags + SRI, import map, <div id="app">
├── app.css               what Bootstrap's utilities cannot say: the sticky tab row
│                         and its edge fades, avatars, contrast fixes, touch sizes.
│                         Holds the body→#app→main→.map-page flex chain the map's
│                         height comes out of — no JS measures a box.
├── pwa/                  manifest.webmanifest and its PNG icons, drawn from favicon.svg;
│                         served at /pwa/ in every build
└── js/
    ├── app.js            mount + router: / and /t/:slug/items|balances|wallets|stays|stats|map|setup
    ├── api.js            fetch wrapper: base path, JSON,
    │                     error envelope → {status, code, params, fields};
    │                     attempt() runs a write and hands back that error
    ├── store.js          per-trip state: trip, labels, items, balances, wallets,
    │                     exchangeRates, stays, stats;
    │                     load(), reload(kind), setStatsDims(dims)
    ├── breakdown.js      the statistics dimension chain, the currency on screen,
    │                     list-or-chart and the date range, one set per trip —
    │                     localStorage only; requestChains() turns the chain into
    │                     the group_by list, each level with day appended
    ├── chartTheme.js     Bootstrap's --bs-* colours and font, resolved for Chart.js
    ├── fmt.js            money(), signed(), rate(), parse(), date() — one cached
    │                     Intl.NumberFormat per locale
    ├── h.js              html = htm.bind(h)
    ├── rates.js          useTotalRates(): the Total's target currency and rates,
    │                     one set per trip, shared by the balances and statistics
    │                     pages — trip.settlement when settled, localStorage
    │                     otherwise; builds the PUT /settlement body
    ├── convert.js        rateFor(), rateBetween(), convert(), combineGroup(), combineSuggestions() —
    │                     the money-combination math behind every page's Total
    ├── collapse.js       showCollapse() — opens a section from outside its own
    │                     toggle: a sidebar link, a map pin, a field in error
    ├── filter.js         itemMatches() — the one needle matcher, shared by the
    │                     item feed and the map
    ├── install.js        useInstall(): keeps the browser's install offer for the
    │                     settings menu, and knows whether the app can be installed here
    ├── days.js           isBeforeTrip() — which days fold into "Before the trip",
    │                     shared by the item feed and the statistics page
    ├── tiles.js          the basemap URL, its zoom ceiling and its attribution
    ├── i18n/
    │   ├── index.js      LANGS, current locale, t(key, params), setLocale()
    │   ├── en.js         source catalog, flat dotted keys
    │   └── cs.js         same keys, Czech
    ├── views/
    │   ├── TripList.js  TripNew.js
    │   ├── Trip.js       title + sticky one-row tabs, picks the tab view
    │   ├── Items.js      day groups (items + transfers merged), empty state, FAB
    │   ├── Balances.js   Total + per-currency, net and settle-up open, jump-to sidebar
    │   ├── Wallets.js    a card per person who tracks a wallet or exchanged money, a balance row per currency;
    │   │                 untracked wallets share one line per person
    │   ├── Stays.js      one card per stay: city in the title, dates, country, website link, search, server
    │   │                 totals with the per-night figure beside each, and, on a multi-currency trip, the Total's
    │   │                 rate form and a converted total line per card; add a stay, or an expense under one
    │   ├── Stats.js      one toolbar (currency, breakdown, dates, list or chart), then the
    │   │                 picked currency's or the Total's breakdown
    │   ├── Map.js        pins from the items' and stays' coordinates (an item without its own sits on
    │   │                 its stay's pin), filters, the
    │   │                 selected pin's expense list
    │   ├── Setup.js      composes the setup sections
    │   └── setup/
    │       ├── PeopleSection.js  WalletsSection.js
    │       ├── CurrenciesSection.js  CountriesSection.js
    │       ├── LabelsSection.js
    │       └── TripSection.js  name / note / dates / link / export / archive
    └── components/
        ├── Shell.js        the one piece of chrome every route shares, app.js
        │                   renders it once around whichever view is current; holds
        │                   the Flash, so a message shows on any route
        ├── ThemeLangMenu.js  language, theme, install; lives only in Shell
        ├── Loading.js      one spinner, everywhere a store field isn't ready yet
        ├── CollapsibleSection.js  one card, folded unless `defaultOpen`, which is read
        │                          once at mount; Bootstrap owns the state from there
        ├── SideNav.js      the jump-to sidebar + mobile pill row, shared by
        │                   any page with a currency-first layout
        ├── RatesForm.js    the "convert to" picker + one rate input per currency,
        │                   shared by every page with a Total; read-only when settled
        ├── TotalRatesPanel.js  RatesForm in a fold whose header says what is missing,
        │                   settle / unlock below it; both Balances and Statistics
        ├── SettledBadge.js "Settled on {date}", wherever a settled trip shows its lock
        ├── MapCanvas.js    the Leaflet instance: imports leaflet on mount, owns
        │                   every node inside the canvas, draws one pin per point
        ├── MapFilters.js   the map's search box, label chips and date range
        ├── StatsChart.js   the Chart.js instance: imports chart.js on mount, owns
        │                   the canvas, rebuilds on data or theme change
        ├── ItemRow.js      name and amount, payer · time · place, labels and links;
        │                   one share under the amount when the whole roster is in equally,
        │                   each person's for any other split
        ├── TransferRow.js  DayGroup.js
        ├── EditButton.js   the pencil that opens a row's modal, named by the row
        ├── EditableValue.js  a setup value that opens its inline input: a button
        ├── ItemModal.js    Expense/Transfer switch + two modes, one component;
        │                   amount, name, payer, split and labels first, the rest under
        │                   *More details* — folded for a new expense, open on an edit
        │                   and whenever the browser or the server refuses a field inside it;
        │                   closing it with unsaved edits asks first
        ├── TransferFields.js  wallet selects, the from/to amount+currency pairs
        ├── SplitEditor.js  mode switch, weights/amounts, calls preview-split
        ├── LabelInput.js   space/comma-separated chips
        ├── Avatar.js  PersonChip.js  LabelBadge.js  Flash.js
        ├── AddToggle.js  FieldError.js  the add button and the field-level
        │                 error message, shared by every setup section
        ├── errText.js      error envelope → the translated message, or a flash of it
        └── splitSummary.js  mode + weights → "equally, 4 ways" — UI wording, UI code
```

State keys are exactly the API's resource names: `trip` (with embedded `people`,
`currencies`, `countries`, `wallets`, `stays`), `labels`, `items` (with `transfers`
alongside), `balances`, `wallets` (the balances report, its own lazily-loaded key),
`stays` (the stays with their totals, likewise), `stats`. The map owns no key of its own: coordinates ride along on every item, so the
tab is a second reading of `items`.

## 3. Data flow

```mermaid
flowchart TD
    api["api.js<br/><i>fetch, envelope → {status, code, params, fields}</i>"]
    store["store.js<br/><i>trip · labels · items · balances · stats</i>"]
    views["views/ + components/"]
    fmt["fmt.js<br/><i>the only place a number becomes text</i>"]
    i18n["i18n/<br/><i>the only place a word exists</i>"]

    api --> store --> views
    views --> fmt
    views --> i18n
    views -- "write" --> api
    api -. "then reload(kind)" .-> store

    style fmt fill:#e9f7ee,stroke:#3f9e5f
    style i18n fill:#fff4e0,stroke:#d2933a
```

Note the dashed arrow: **a write is followed by a re-read, never by a local mutation.**

## 4. The seven rules

1. **Format, never calculate — with exactly one exception.** Amounts arrive as plain
   JSON numbers, some with six fraction digits (`owed`, `net`, `by_person`). Render
   them through `fmt.money(value)`, which does grouping, separators and **0–2 fraction
   digits** — nothing else. The extra places exist so the server never rounds per item;
   the screen never shows them. **Never add, subtract or accumulate a column of
   amounts**: they are float64, and the backend ships every total, subtotal and balance
   pre-summed from SQL over integers.

   A direct consequence: the feed's per-day, per-currency subtotal comes from
   `items.day_totals` — one `GROUP BY` alongside the item query, never a client-side
   sum over the day's rows. The same discipline holds on the statistics page: each
   level of a nested breakdown renders its own grouping's row — the API answers a
   chain's prefixes for exactly that — and no level is ever summed from the one
   below it. The chart view draws those same rows, each bar or segment one
   grouping's row, by two rules for any chain: the first dimension is the axis —
   columns for `day`, empty up to the last day with spend, horizontal bars
   otherwise — and every later one splits each bar into a series per combination
   of their values, stacked unless one of them is `label`, whose overlapping rows
   stand side by side.

   Two more additions live on the statistics page, both summing over `day` alone —
   days partition a trip's items, so neither can count an item twice:
   - days before the trip's `start_date` fold into one "Before the trip" row, list
     and chart alike, as they do in the item feed;
   - every level is also requested grouped by day, in the tab's one request, and with
     a date range picked the page keeps the days inside it and sums each level over
     them. A level is never summed from the one below it, so overlapping labels stay
     exact.

   The exception is each page's own Total — on statistics, balances and accommodation: a switch
   alongside the currencies that multiplies each grouped total (statistics) or each
   person's net and each settle-up suggestion (balances, netted by unordered person
   pair) or each stay's total and per-night figure (accommodation) by a rate the user typed, **rounds each product to two places**, and sums
   those rounded figures across currencies. It is all-or-nothing — the Total renders
   nothing but the rate form until every currency has a positive rate, never a partial
   sum quietly missing one. That sum is the only place the frontend adds two amounts,
   and every operand is already the user's own guesswork. The Total's rates come from
   `useTotalRates`: the trip's `settlement` when the trip is settled, `localStorage`
   otherwise, shared between the three pages so one rate set serves all. They reach the
   server only as the agreement *Fix rates & settle* sends, and they apply to the Total
   alone — a currency's own balance, settle-up figure and statistics stay as the server
   computed them. The rate form offers each person's average
   rate of what they spent, from `GET /exchange-rates`, as a link that fills the input;
   `rateBetween()` inverts it when the pair runs the other way — a ratio, not an
   amount, so the one division is allowed. `fmt.rate()` formats it.

2. **No split computation.** `item.split.shares` arrives resolved: one entry per person
   in roster order, `owed: null` for anyone left out (render a dash), `owed: 0` meaning
   they are in the split and rounding gave them nothing. Map the list as given.
   `split.mode` and `weight` are for prefilling the form and for `splitSummary()`. Live
   numbers in the modal come from `POST /items/preview-split`, fired on `change` of an
   amount, a weight or a person checkbox — not on every keystroke. If the request
   fails, the preview greys out; it never guesses.

3. **Writes, then re-read.** After any successful `POST`/`PATCH`/`DELETE`, call
   `store.reload('items')` (or `'trip'`, `'labels'`, …) and let Preact diff. No
   client-side row insertion, no local mutation of amounts, no optimistic updates. One
   extra `GET` per save is the price of never being wrong.

4. **Errors are rendered from code + params; the server sends no text.**
   `error.fields[name]` is `{code, params}` — render `t('err.' + code, params)` under
   the matching input, and `t('err.' + error.code, error.params)` in the flash for a
   field-less error. A code the catalog does not know renders as the code and its params
   (`sum_mismatch · diff 3`) — ugly on purpose, and `test_i18n.py` makes sure it never
   ships. Numbers inside `params` go through `fmt` like any other number.

   `api.js` adds two codes of its own: `bad_response` for an answer that is not the
   API's, such as a proxy's HTML page, and `unreachable` for no answer. These and
   `internal_error` name the request and its status, and their flash stays until closed;
   every other flash goes after 6 seconds. A repeat of a message still on screen
   replaces it.

   **Input goes the other way.** The API takes canonical decimals only (`18400.50`), so
   `fmt.parse(text)` turns whatever the user typed in the current locale (`18 400,50`,
   `18,400.50`, `18400,5`) into canonical form before it is sent — for `amount`,
   weights, exact shares, `default_weight`, `lat`, `lon`. The server knows no
   separators; the client knows exactly one locale, with one allowance: a phone keypad
   follows the device's region, so where the comma groups, a lone comma that cannot be
   grouping thousands is the decimal separator — `13,50` is `13.50`, `0,007` is `0.007`,
   `1,350` stays 1350.

5. **Unknown fields are ignored**, so a backend addition can never break a view. This
   is what let the backend ship ahead of the frontend, and it stays true afterwards.

6. **Keys and formatters.** Every list render has `key=${id}`. `fmt.js` builds one
   `Intl.NumberFormat` per locale and caches it — constructing one per cell is the only
   real performance trap in this app.

7. **No literal UI text in a component.** Every user-visible string goes through
   `t(key, params)`; components contain keys, not words.
   - **Catalogs** are flat ES modules with `{name}` interpolation only.
   - **Plurals** are separate keys per CLDR category: `t('items.count', {n: 3})` picks
     `items.count.` + `Intl.PluralRules(locale).select(3)` — `one/other` for English,
     `one/few/many/other` for Czech. The catalog author never writes the rule; the
     browser has it.
   - **Numbers and dates never come from a catalog.** `fmt.money()` and `fmt.date()`
     take the current locale, so Czech renders `18 400,50` and `po 14. 9.` without a
     single translated string.
   - **Locale** is `localStorage['lang']`, else the first `navigator.languages` entry
     whose prefix is in `LANGS`, else `en`. `setLocale()` sets `<html lang>`, writes
     storage and re-renders the root — no reload.
   - **Text that is not the UI's** — item names, label names, country and person names
     — is user data and is never translated. Country flags are data. Error text arrives
     as a `code`. The API has no language.
   - **Adding a language** is: copy `en.js`, translate, add the code to `LANGS`.
     `test_i18n.py` refuses a catalog with a missing or extra key.

**`occurred_at` is a wall time in the row's own zone on the wire.** `fmt.wallTime()` /
`fmt.wallClock()` read its digits as they are, `toInputValue` / `fromInputValue` hand
the same digits to and from the datetime input, and `fmt.nowIn(zone)` prefills a new
entry. A day (`YYYY-MM-DD`) is formatted in UTC so every viewer sees the same date.
Rows group on `day` and merge on `trip_occurred_at`. A row prints its `occurred_tz`
beside its time when that differs from the trip's. The entry modal carries a zone
picker: it opens on the row's zone when editing, and on the last zone saved in the
trip (`zones.js`, `localStorage`) else the trip's when creating. Changing the zone of
a row and leaving its time as it was sends `occurred_tz` alone (the instant stays);
editing the time sends both. A component never parses or formats a date by hand, and
the viewer's own zone enters nowhere.

**Theme** is `localStorage['theme']`, else the system's `prefers-color-scheme`, applied
in `index.html` before the first paint. Text and controls keep a 4.5:1 contrast in both
themes; `app.css` holds the few Bootstrap colours that need raising for it. Either theme
sets `color-scheme`, so the controls the browser draws match the page.

**Every control is a real one.** A value that opens an editor is a `<button>`, every
input has a label or an `aria-label`, and an icon-only button names what it acts on.

## 5. Call budget per screen

A tab is a URL (`/t/{slug}/{tab}`) but a tab switch is still a client-side route
change, not a page load — `app.js` intercepts it, so `store.trip` and any tab
already visited stay in memory. Each tab loads only what it needs the first time
it opens; landing straight on a tab via a direct link or a hard refresh pays for
`trip` too, since nothing is cached yet.

| Screen | Calls | Notes |
|---|---|---|
| Trip list | 1 | `GET /trips` |
| Open a trip (Items tab) | 3, parallel | `GET /trips/{slug}`, `/items`, `/labels` |
| Balances tab, first open | 2 | `GET /balances`, then `/exchange-rates` for the Total's rate form — `trip` is already in the store |
| Wallets tab, first open | 2, parallel | `GET /wallets` and `/exchange-rates` — `trip` is already in the store |
| Accommodation tab, first open | 2 (1 on a single-currency trip) | `GET /stays`, then `/exchange-rates` for the Total's rate form — `trip` is already in the store; an item write clears `store.stays`, so an open tab refetches its totals |
| Stats tab, first open | 1 | `GET /stats?group_by=…` — `trip` is already in the store |
| Changing the breakdown | 1 | the chain is a new `group_by`, so the answer is refetched |
| Changing the shown currency | 0 | every grouping already carries every currency; the first switch to Total costs 1, `GET /exchange-rates`, unless Balances or Wallets loaded it |
| Changing the date range | 0 | every level already came grouped by day; the days are filtered |
| Map tab, any open | 0 | it reads `store.items`, which the feed already loaded, and `trip.stays` |
| Setup tab, any open | 1 | `GET /labels` — the usage counts it shows move with item writes, so it refetches every time |
| Balances/Wallets/Stats/Setup, cold (direct link) | 2, or 3 for Balances/Wallets | `GET /trips/{slug}` plus that tab's own endpoints |
| Revisiting a loaded tab | 0 | already in the store |
| Open the edit modal | 0 | the item or transfer is already in `store.items`/`store.transfers` |
| Type in the modal | 0 | labels filtered from `store.labels` client-side |
| Change amount or split | 1 | `preview-split` on `change`, not on input — expense mode only, never for a transfer |
| Save an item or a transfer | 2 | the write, then `GET /items` (plus `/labels` if the save changed the item's label set); a transfer or item write also invalidates `store.wallets`/`store.balances`/`store.exchangeRates` so those refetch on next open |
| Setup edit | 2 | the write, then `GET /trips/{slug}` (or `/labels`) |
| Save or delete a stay | 3, or 4 | the write, then `GET /stays` and `GET /trips/{slug}` for the item form's picker, plus `GET /items` once the feed is loaded — a delete detaches items |
| Settle or unlock | 2 | `PUT` or `DELETE /settlement`, then `GET /trips/{slug}` |

The shell also asks `GET /version` once per page load, for the build id the settings menu shows.
It is chrome, not a screen — a tab switch or route change never repeats it — so the
table above does not count it, `count_requests` skips it unless a test names it, and
a failed or missing answer just leaves the menu without a build.

Anything above this is a bug, and `test_call_budget.py` says so. A cold `GET
/trips/{slug}` may still come back as a 304 (see `design/ARCHITECTURE.md` §1,
`ETagMiddleware`) — that saves bytes, not the request itself, so it still counts
here.

## 6. Working without the backend

```bash
make test_frontend   # no DB, no uvicorn, no backend
```

The suite runs against `tests/frontend/mockapi.py`, a generic engine that serves the
same `static/` directory the real app does plus the routes the fixture file declares.
**The fixture JSON is the source of truth**: every path, body and error envelope is
written in the file, and the engine knows nothing about trips, splits or balances.
The grammar, the resolution rules and the conftest fixtures are in
[`MOCKAPI.md`](MOCKAPI.md).

**It does no arithmetic, ever.** `preview-split` is a canned body in the fixture, a
resolved split was written out by hand, and nothing served is computed. The moment the
mock computes a split there are two implementations of the allocation rule, and the
frontend suite starts passing against the wrong one.

## 7. Tests

`tests/frontend/` owns rendering and interaction, and runs a real Chromium against
`tests/frontend/mockapi.py` serving canned JSON. It is the browser and the fixtures, and
that is all it needs — ruff bans an `app.*` import here, because a frontend test that
wants the database is a backend test in the wrong directory.

```
tests/frontend/
├── conftest.py          mock API on a free port, page fixture, route helpers
├── mockapi.py           the JSON-driven engine, see §6
├── fixtures/
│   ├── trip.json        the resting state: 4 people, 2 currencies, resolved splits
│   ├── empty.json       a trip with no items, for the empty states
│   ├── hostile.json     markup in names and labels, for escaping
│   ├── routes.json      the routes and errors every trip fixture shares
│   └── errors/          one file per envelope: 404, 409_in_use, 422_shares, 500_html
├── map/                 the map tab's suites, with the pins, page fixtures and
│   ├── conftest.py      items-stub helper they share
│   └── test_*.py
├── stats/               the statistics tab's suites, with the picker and chart
│   ├── conftest.py      helpers and the before-trip page fixture they share
│   └── test_*.py
├── setup/               the Setup tab's suites: add/rename (test_crud.py) and
│   ├── conftest.py      delete + confirmation (test_delete.py), sharing
│   │                   setup_card
│   └── test_*.py
└── test_*.py
```

**CDN files are downloaded once.** Every test starts with an empty browser cache, so the
mock serves Bootstrap, Preact and the rest from `.cdn-cache/` ([`MOCKAPI.md`](MOCKAPI.md)
§3). Once that is filled the suite runs offline.

**Tile requests never leave the machine.** The browser is launched with
`tile.openstreetmap.org` unresolvable, so the suite cannot be slowed by the tile server,
cannot fail when it is down, and never sends it CI traffic. A map test may assert which
tiles were asked for; none of them ever arrives.

**Two data mechanisms, and the choice is not a matter of taste.** Baseline `GET`s come
from the mock server — that is the app's resting state. Everything else — writes, error
envelopes, `preview-split`, slow or failing responses — is stubbed per test with
`page.route`, so a `409`, a mismatched-shares `422` or a 500 with an HTML body is one
line instead of a backend state that has to be manufactured.

**`preview-split` is always canned.** This suite asserts *"renders what the server
returned"*. Whether 18 400 ISK across four people is 4 600 each is a backend question,
asked in exactly one backend file. That is rule 2 as a test-layout rule.

**Two numbers are the page's own, and only those are asserted here**: a statistics
row's percentage of its parent, and a date range's sum of the day rows inside it
(`mergeRows` in `Stats.js`). No endpoint returns either, so no backend test can.

**Fixture values are copied from what the backend actually produced**, and a fixture
is updated in the same commit as the contract change that moves it. The browsable
truth to copy from is `/docs` on a running server, or the committed `openapi.json`.

Anything under `tests/` follows
[`skills/writing-unit-tests`](../skills/writing-unit-tests/SKILL.md).
