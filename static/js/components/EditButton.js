import { html } from '../h.js';
import { t } from '../i18n/index.js';

// The one Edit button: item rows, transfer rows and stay cards all open their modal with it.
// `name` says what it edits, for a screen reader meeting a column of identical pencils.
export function EditButton({ name, onClick }) {
  return html`
    <button type="button" class="btn btn-sm btn-outline-secondary border-0 flex-shrink-0"
            title=${t('action.edit')} aria-label=${t('action.edit_named', { name })} onClick=${onClick}>
      <i class="bi bi-pencil"></i>
    </button>
  `;
}
