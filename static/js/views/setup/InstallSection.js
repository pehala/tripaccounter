import { useState } from 'preact/hooks';
import { html } from '../../h.js';
import { t } from '../../i18n/index.js';
import { useInstall } from '../../install.js';

// Absent inside the installed app. Where the browser has made no install offer, the
// link explains how to install from the browser's own menu.
export function InstallSection() {
  const { installed, install } = useInstall();
  const [manual, setManual] = useState(false);

  if (installed) return null;

  return html`
    <div class="card shadow-sm mt-3">
      <div class="card-header fw-semibold">${t('install.title')}</div>
      <div class="card-body">
        <a href="#" onClick=${(e) => { e.preventDefault(); setManual(!install()); }}>
          <i class="bi bi-phone me-1"></i>${t('install.link')}
        </a>
        ${manual && html`<div class="mt-2" role="status">${t('install.manual')}</div>`}
        <div><small class="text-body-secondary">${t('install.hint')}</small></div>
      </div>
    </div>
  `;
}
