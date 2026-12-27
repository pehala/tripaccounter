import { useState } from 'preact/hooks';
import { html } from '../h.js';
import { reload } from '../store.js';
import { t } from '../i18n/index.js';
import { api, attempt } from '../api.js';
import { routeError } from './errText.js';
import { FieldError } from './FieldError.js';
import { RatesForm } from './RatesForm.js';
import { CollapsibleSection } from './CollapsibleSection.js';

// The Total's rate form plus settle / unlock, shared by balances and statistics. The
// form is folded so the figures lead; its header says what is missing while it is, and
// settle / unlock stay outside it. `open` starts it unfolded.
export function TotalRatesPanel({ trip, rates, locale, open = false }) {
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function write(confirmKey, request) {
    if (!window.confirm(t(confirmKey, { code: rates.target.code }))) return;
    setBusy(true);
    setError(null);
    const err = await attempt(request());
    setBusy(false);
    if (err) setError(Object.values(routeError(err, locale))[0] ?? null);
    else await reload('trip');
  }

  const settle = () => write('settlement.settle_confirm',
    () => api.put(`/trips/${trip.slug}/settlement`, rates.settlementBody()));
  const unlock = () => write('settlement.unlock_confirm',
    () => api.del(`/trips/${trip.slug}/settlement`));

  const settled = Boolean(rates.settlement);

  return html`
    <${CollapsibleSection} id="total-rates" icon="bi-calculator" defaultOpen=${open}
                           title=${settled ? t('rates.settled_rates') : t('rates.your_rates')}
                           summary=${rates.ready ? null : t('rates.missing')}>
      <${RatesForm} trip=${trip} target=${rates.target} values=${rates.values} readOnly=${settled}
                    onTargetChange=${rates.onTargetChange} onRateChange=${rates.onRateChange} />
    <//>
    ${rates.ready && html`
      <div class="d-flex flex-wrap align-items-center gap-2 mb-2 settlement-controls">
        <span class="small text-body-secondary me-auto">${t('rates.total_note')}</span>
        ${settled && html`
          <button type="button" class="btn btn-sm btn-outline-secondary" disabled=${busy} onClick=${unlock}>
            <i class="bi bi-unlock"></i> ${t('settlement.unlock')}</button>
        `}
        ${!settled && rates.settleable && html`
          <button type="button" class="btn btn-sm btn-primary" disabled=${busy} onClick=${settle}>
            <i class="bi bi-lock"></i> ${t('settlement.settle')}</button>
        `}
      </div>
    `}
    <${FieldError} error=${error} locale=${locale} />
  `;
}
