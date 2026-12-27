import { html } from '../h.js';
import { t } from '../i18n/index.js';

// A setup value that opens its own inline input. A real button, so the keyboard reaches
// it, with a pencil that says it can be changed.
export function EditableValue({ onClick, cls = '', children }) {
  return html`
    <button type="button" class="editable ${cls}" title=${t('action.edit')} onClick=${onClick}>${children}<i class="bi bi-pencil"></i></button>
  `;
}
