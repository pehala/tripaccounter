import { useState } from 'preact/hooks';
import { html } from '../h.js';
import { t, LANGS, getLocale, setLocale } from '../i18n/index.js';
import { date, dateTime } from '../fmt.js';
import { useInstall } from '../install.js';

function currentTheme() {
  return document.documentElement.dataset.bsTheme === 'dark' ? 'dark' : 'light';
}

// Language, theme and install controls, identical on every page (trip list, new-trip form,
// every trip tab) — not tied to a trip being loaded. `version` is the running build
// ({ version, built_at }) or null; the menu ends with it when there is one.
// The install item shows only where the app can be installed. Where the browser has made
// no install offer, the item explains how to install from the browser's own menu.
export function ThemeLangMenu({ version }) {
  const [theme, setTheme] = useState(currentTheme());
  const { installable, install } = useInstall();
  const [manual, setManual] = useState(false);
  const locale = getLocale();

  function toggleTheme() {
    const next = theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.bsTheme = next;
    localStorage.setItem('theme', next);
    const bar = document.querySelector('meta[name=theme-color]');
    bar.content = bar.dataset[next];
    setTheme(next);
  }

  function onInstall(e) {
    if (install()) return;
    e.stopPropagation(); // Bootstrap closes the menu on a click; the directions show in it
    setManual(true);
  }

  return html`
    <div class="dropdown">
      <button class="btn btn-sm btn-outline-secondary" data-bs-toggle="dropdown" aria-expanded="false" aria-label=${t('settings.menu')}>
        <i class="bi bi-gear"></i> <span class="d-none d-sm-inline">${t('settings.menu')}</span>
      </button>
      <ul class="dropdown-menu dropdown-menu-end">
        <li><h6 class="dropdown-header">${t('settings.menu')}</h6></li>
        ${Object.keys(LANGS).map((lang) => html`
          <li key=${lang}>
            <button class="dropdown-item ${lang === locale ? 'active' : ''}" type="button"
                    onClick=${() => setLocale(lang)}>${t(`lang.${lang}`)}</button>
          </li>
        `)}
        <li><hr class="dropdown-divider" /></li>
        <li>
          <button class="dropdown-item" type="button" onClick=${toggleTheme}>
            <i class="bi me-2 ${theme === 'dark' ? 'bi-sun' : 'bi-moon'}"></i>
            ${theme === 'dark' ? t('theme.light') : t('theme.dark')}
          </button>
        </li>
        ${installable && html`
          <li>
            <button class="dropdown-item" type="button" onClick=${onInstall}>
              <i class="bi bi-phone me-2"></i>${t('install.link')}
            </button>
          </li>
          ${manual && html`
            <li><span class="dropdown-item-text small" role="status">${t('install.manual')}</span></li>
          `}
        `}
        ${version?.version && html`
          <li><hr class="dropdown-divider" /></li>
          <li>
            <span class="dropdown-item-text small text-body-secondary" data-testid="build-version"
                  title=${version.built_at ? dateTime(version.built_at, locale) : undefined}>
              ${version.version}${version.built_at && ` · ${date(version.built_at, locale)}`}
            </span>
          </li>
        `}
      </ul>
    </div>
  `;
}
