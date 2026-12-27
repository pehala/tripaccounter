import { useEffect, useRef } from 'preact/hooks';
import { html } from '../h.js';
import { useStore, load } from '../store.js';
import { t, getLocale } from '../i18n/index.js';
import { dateRange } from '../fmt.js';
import { Items } from './Items.js';
import { Balances } from './Balances.js';
import { Wallets } from './Wallets.js';
import { Stays } from './Stays.js';
import { Stats } from './Stats.js';
import { Map } from './Map.js';
import { Setup } from './Setup.js';
import { Flash } from '../components/Flash.js';
import { Loading } from '../components/Loading.js';

const TABS = [
  ['items', 'nav.items'],
  ['balances', 'nav.balances'],
  ['wallets', 'nav.wallets'],
  ['stays', 'nav.stays'],
  ['stats', 'nav.stats'],
  ['map', 'nav.map'],
  ['setup', 'nav.setup'],
];

export function Trip({ slug, tab }) {
  const store = useStore();
  const navRef = useRef(null);
  const tabsRef = useRef(null);

  useEffect(() => {
    if (store.slug !== slug) load(slug);
  }, [slug]);

  // Only the tab row sticks; the title above it scrolls away. The day separator and
  // the pill row stick just below it, so its height is tracked instead of guessed.
  useEffect(() => {
    if (!navRef.current) return;
    const observer = new ResizeObserver(([entry]) => {
      document.documentElement.style.setProperty('--header-h', `${entry.target.offsetHeight}px`);
    });
    observer.observe(navRef.current);
    return () => observer.disconnect();
  }, [store.trip]);

  // The tabs scroll sideways on a phone, so the current one is brought into the row.
  // Moving the row's own scrollLeft leaves the page where it is.
  useEffect(() => {
    const row = tabsRef.current;
    const active = row?.querySelector('.active');
    if (active) row.scrollLeft = active.offsetLeft - (row.clientWidth - active.offsetWidth) / 2;
  }, [store.trip, tab]);

  if (store.slug !== slug || !store.trip) {
    if (store.error?.status === 404) {
      return html`<div class="container py-4">
        <h1 class="h4">${t('notfound.title')}</h1>
        <p class="text-body-secondary">${t('notfound.body')}</p>
      </div>`;
    }
    if (store.error) return html`<div class="container py-4"><p class="text-danger">${t('app.error')}</p></div>`;
    return html`<${Loading} />`;
  }

  const trip = store.trip;
  const locale = getLocale();
  const flags = trip.countries.map((c) => c.flag).filter(Boolean).join(' ');
  const currencyCodes = trip.currencies.map((c) => c.code).join(', ');
  const subtitle = [
    dateRange(trip.start_date, trip.end_date, locale),
    t('header.people', { n: trip.people.length }),
    flags,
    currencyCodes,
  ].join(' · ');

  return html`
    <${Flash} />
    <header class="bg-body">
      <div class="container d-flex align-items-baseline column-gap-2 flex-wrap pt-3 pb-1">
        <h1 class="h5 mb-0">${trip.name}</h1>
        <small class="text-body-secondary">${subtitle}</small>
      </div>
    </header>
    <!-- Links doing real page loads, not ARIA tabs: aria-current marks the one
         we are on, which is what a screen reader wants from a nav. -->
    <nav class="bg-body border-bottom sticky-top" ref=${navRef} aria-label=${t('nav.sections')}>
      <div class="container">
        <ul class="nav nav-underline trip-tabs position-relative" ref=${tabsRef}>
          ${TABS.map(([key, labelKey]) => html`
            <li key=${key} class="nav-item">
              <a class="nav-link ${key === tab ? 'active' : ''}"
                 aria-current=${key === tab ? 'page' : null}
                 href="/t/${slug}/${key}">${t(labelKey)}</a>
            </li>
          `)}
        </ul>
      </div>
    </nav>

    <main class="container py-3 d-flex flex-column flex-grow-1">
      ${tab === 'items' && html`<${Items} />`}
      ${tab === 'balances' && html`<${Balances} />`}
      ${tab === 'wallets' && html`<${Wallets} />`}
      ${tab === 'stays' && html`<${Stays} />`}
      ${tab === 'stats' && html`<${Stats} />`}
      ${tab === 'map' && html`<${Map} />`}
      ${tab === 'setup' && html`<${Setup} />`}
    </main>
  `;
}
