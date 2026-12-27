import { html } from '../h.js';
import { showCollapse } from '../collapse.js';

// Links are plain `<a href="#id">` — the tab is the URL path (Trip.js's `tab`
// prop), not the hash, so native anchor scrolling, copy-link and open-in-tab
// all work for free (`scroll-margin-top` in app.css clears the sticky tabs).
// A section link also opens its target via the Collapse API in onClick, since
// `data-bs-toggle` would swallow the anchor's own scroll.
function NavEntry({ id, label, groups }) {
  return html`
    <div class="mb-3">
      <a href="#cur-${id}" class="currency-code d-block py-1 link-body-emphasis text-decoration-none">${label}</a>
      ${groups.map((g) => html`
        <a key=${g.key} href="#sec-${id}-${g.key}" class="d-block border-start ps-3 py-1 small text-body-secondary text-decoration-none"
           onClick=${() => showCollapse(`sec-${id}-${g.key}-body`)}>${g.title}</a>
      `)}
    </div>
  `;
}

// `entries: {id, label, groups: [{key, title}]}[]`. Order (e.g. Total first)
// and content are entirely the caller's responsibility.
export function SideNav({ entries, ariaLabel }) {
  return html`
    <nav class="side-nav" aria-label=${ariaLabel}>
      ${entries.map((entry) => html`<${NavEntry} key=${entry.id} id=${entry.id} label=${entry.label} groups=${entry.groups} />`)}
    </nav>
  `;
}

// Phone-width companion: currency-only pills, no sub-links — each currency's
// sections are close together once you land there, so a second-level jump
// isn't worth the width it would cost on a narrow screen.
export function MobilePillNav({ entries }) {
  return html`
    <div class="d-md-none side-nav-mobile mb-2 bg-body-tertiary py-1">
      <div class="nav nav-pills flex-row flex-nowrap overflow-x-auto gap-1">
        ${entries.map((entry) => html`
          <a key=${entry.id} href="#cur-${entry.id}" class="btn btn-sm btn-outline-secondary bg-body text-nowrap">${entry.label}</a>
        `)}
      </div>
    </div>
  `;
}
