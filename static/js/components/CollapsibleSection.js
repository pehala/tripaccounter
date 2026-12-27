import { useState } from 'preact/hooks';
import { html } from '../h.js';

// Plain Bootstrap button + `.collapse` div, no custom JS state (same idiom as
// SplitEditor.js). `parentId`, if given, makes every section sharing it an
// accordion via `data-bs-parent`. Callers own the id scheme
// (`sec-{ownerId}-{group}` bodies, `sec-accordion-{ownerId}` parent) — safe to
// reuse across pages only because statistics and balances are never mounted at once.
// `anchor` marks a section as one of SideNav's jump-to targets, clearing the
// sticky header on scroll (app.css `.scroll-anchor`) — not every caller is one.
export function CollapsibleSection({ id, parentId, icon, title, summary, children, defaultOpen = false, anchor = false }) {
  const bodyId = `${id}-body`;
  // Read once: Bootstrap owns the open state from here on, and a re-render that changed
  // these classes would undo what the user toggled.
  const [initiallyOpen] = useState(defaultOpen);

  return html`
    <div id=${id} class="bg-body border rounded mb-2 ${anchor ? 'scroll-anchor' : ''}">
      <button class="btn btn-sm w-100 text-start d-flex align-items-center gap-2 px-3 py-2 ${initiallyOpen ? '' : 'collapsed'}" type="button"
              data-bs-toggle="collapse" data-bs-target="#${bodyId}" aria-expanded=${String(initiallyOpen)}>
        <i class="bi ${icon}"></i>
        <span class="fw-semibold text-nowrap">${title}</span>
        <span class="text-body-secondary ms-auto small text-end">${summary}</span>
        <i class="bi bi-chevron-down"></i>
      </button>
      <div class="collapse ${initiallyOpen ? 'show' : ''}" id=${bodyId} data-bs-parent=${parentId ? `#${parentId}` : undefined}>
        <div class="px-3 pb-3 border-top pt-2">${children}</div>
      </div>
    </div>
  `;
}
