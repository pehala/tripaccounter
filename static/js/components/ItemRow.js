import { html } from '../h.js';
import { t } from '../i18n/index.js';
import { money, wallClock, wallTime } from '../fmt.js';
import { Avatar } from './Avatar.js';
import { EditButton } from './EditButton.js';
import { LabelBadge } from './LabelBadge.js';

// What it was, who paid, how much. Everybody in, equally, is the default split, so its
// one share shows once under the amount; any other split lists each person's. Everybody
// is the roster: an inactive person left out has no entry in `shares` at all.
// `inStay` is a row listed under its own stay: the card already says where and which
// stay, and there is no day header above it, so the row carries its date instead.
export function ItemRow({ item, trip, locale, onSelect, inStay = false }) {
  const payer = trip.people.find((p) => p.id === item.payer_id);
  const country = trip.countries.find((c) => c.id === item.country_id);
  const wallet = (trip.wallets || []).find((w) => w.id === item.wallet_id);
  const stay = !inStay && (trip.stays || []).find((candidate) => candidate.id === item.stay_id);
  const walletIsPayerDefault = wallet && payer && wallet.person_id === payer.id && wallet.is_default;
  const time = (inStay ? wallClock(item.occurred_at, locale) : wallTime(item.occurred_at))
    + (item.occurred_tz !== trip.timezone ? ` ${item.occurred_tz}` : '');
  const hasMap = Boolean(item.map_url || (item.lat && item.lon));
  const mapHref = item.map_url
    || `https://www.google.com/maps/search/?api=1&query=${item.lat},${item.lon}`;
  const { mode, shares } = item.split;
  const owedBy = (person) => shares.find((s) => s.person_id === person.id)?.owed ?? null;
  const sharedByAll = mode === 'equal' && trip.people.every((person) => owedBy(person) !== null);

  return html`
    <div class="list-group-item item-row d-flex gap-2 py-2 px-3">
      <span class="flex-grow-1 min-w-0">
        <span class="d-flex gap-2 justify-content-between">
          <span class="item-name fw-semibold min-w-0">${item.name}</span>
          <span class="num text-nowrap fw-bold">${money(item.amount, locale)} ${item.currency_code}</span>
        </span>
        <span class="d-flex gap-2 justify-content-between text-body-secondary">
          <small class="item-meta"><${Avatar} person=${payer} /> ${t('items.paid_by', { name: payer?.name || '' })}${wallet && !walletIsPayerDefault ? ` · ${wallet.name}` : ''} · ${time}${!inStay && country ? html` · <span title=${country.name}>${country.flag} ${item.city || country.name}</span>` : ''}</small>
          ${sharedByAll && shares.length > 1 && html`
            <small class="item-each num text-nowrap">${t('split.each', { amount: money(shares[0].owed, locale) })}</small>
          `}
        </span>
        ${(item.labels.length > 0 || stay || hasMap) && html`
          <small class="d-flex flex-wrap align-items-center row-gap-1 column-gap-2 mt-1">
            ${item.labels.length > 0 && html`<span>${item.labels.map((name) => html`<${LabelBadge} key=${name} name=${name} />`)}</span>`}
            ${stay && html`<a class="item-stay text-body-secondary text-decoration-none" href="/t/${trip.slug}/stays#stay-${stay.id}"><i class="bi bi-house-door"></i> ${stay.name}</a>`}
            ${hasMap && html`<a class="icon-link-btn text-body-secondary" href=${mapHref} target="_blank" rel="noopener noreferrer"
                                title=${t('items.map')} aria-label=${t('items.map')}><i class="bi bi-geo-alt"></i></a>`}
          </small>
        `}
        ${!sharedByAll && html`
          <small class="owed num d-block mt-1">
            ${trip.people.map((person) => {
              const owed = owedBy(person);
              if (owed === null) return '';
              return html`
                <span key=${person.id}>
                  <${Avatar} person=${person} />${money(owed, locale)} ${item.currency_code}
                </span>
              `;
            })}
          </small>
        `}
      </span>
      <${EditButton} name=${item.name} onClick=${() => onSelect?.(item)} />
    </div>
  `;
}
