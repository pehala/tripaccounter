import { html } from '../h.js';
import { money, wallTime } from '../fmt.js';
import { Avatar } from './Avatar.js';
import { EditButton } from './EditButton.js';

// Same shell as ItemRow, so the two kinds of feed row line up - the amount is
// muted rather than bold, so it never reads as spending (design/WALLETS.md §1.8).
// The wallet flow stands where an item has its name; time and note go under it, and an
// exchange puts what arrived under what left, so neither line outgrows a phone.
export function TransferRow({ transfer, trip, locale, onSelect }) {
  const wallet = (id) => (trip.wallets || []).find((w) => w.id === id);
  const owner = (id) => trip.people.find((p) => p.id === wallet(id)?.person_id);
  const fromWallet = wallet(transfer.from_wallet_id);
  const toWallet = wallet(transfer.to_wallet_id);
  const fromOwner = owner(transfer.from_wallet_id);
  const toOwner = owner(transfer.to_wallet_id);
  const time = wallTime(transfer.occurred_at) + (transfer.occurred_tz !== trip.timezone ? ` ${transfer.occurred_tz}` : '');
  const isExchange = transfer.from_currency_code !== transfer.to_currency_code;

  return html`
    <div class="list-group-item d-flex gap-2 transfer-row py-2 px-3">
      <span class="flex-grow-1 min-w-0">
        <span class="d-flex align-items-center flex-wrap column-gap-2">
          <span class="d-inline-flex align-items-center gap-1"><${Avatar} person=${fromOwner} />${fromWallet?.name}</span>
          <i class="bi bi-arrow-right text-body-secondary"></i>
          <span class="d-inline-flex align-items-center gap-1"><${Avatar} person=${toOwner} />${toWallet?.name}</span>
        </span>
        <small class="text-body-secondary d-block"><i class="bi bi-arrow-left-right"></i> ${time}${transfer.note ? ` · ${transfer.note}` : ''}</small>
      </span>
      <span class="text-end num text-nowrap text-body-secondary">
        ${money(transfer.from_amount, locale)} ${transfer.from_currency_code}
        ${isExchange && html`<span class="d-block"><i class="bi bi-arrow-right"></i> ${money(transfer.to_amount, locale)} ${transfer.to_currency_code}</span>`}
      </span>
      <${EditButton} name=${`${fromOwner?.name} ${fromWallet?.name} → ${toOwner?.name} ${toWallet?.name}`}
                     onClick=${() => onSelect?.(transfer)} />
    </div>
  `;
}
