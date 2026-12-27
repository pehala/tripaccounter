import { useEffect, useState } from 'preact/hooks';
import { html } from '../h.js';
import { api } from '../api.js';
import { t, getLocale } from '../i18n/index.js';
import { dateRangeWithYear } from '../fmt.js';
import { SettledBadge } from '../components/SettledBadge.js';
import { Loading } from '../components/Loading.js';

export function TripList() {
  const [trips, setTrips] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.get('/trips').then((r) => setTrips(r.trips)).catch(setError);
  }, []);

  return html`
    <div class="container py-4">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h1 class="h4 mb-0">${t('trips.title')}</h1>
        <a href="/trips/new" class="btn btn-primary btn-sm">${t('trips.new')}</a>
      </div>
      ${error && html`<p class="text-danger">${t('app.error')}</p>`}
      ${!error && !trips && html`<${Loading} />`}
      ${!error && trips && html`
        ${trips.length === 0 && html`<p class="text-body-secondary">${t('trips.empty')}</p>`}
        <div class="list-group shadow-sm">
          ${trips.map((trip) => html`
            <a key=${trip.id} class="list-group-item list-group-item-action" href="/t/${trip.slug}">
              <span class="d-flex flex-wrap align-items-center gap-2 fw-semibold text-body">${trip.name}
                ${trip.settled_at && html`<${SettledBadge} settlement=${trip} locale=${getLocale()} />`}</span>
              <small class="text-body-secondary">
                ${[dateRangeWithYear(trip.start_date, trip.end_date, getLocale()), trip.timezone, t('header.people', { n: trip.people_count })]
                  .filter(Boolean).join(' · ')}
              </small>
            </a>
          `)}
        </div>
      `}
    </div>
  `;
}
