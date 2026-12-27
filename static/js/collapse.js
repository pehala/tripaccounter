// Opens a section from a click that isn't on its own `data-bs-toggle` trigger — a
// sidebar link whose `href` must still scroll natively, a map pin, a field in error.
export function showCollapse(id) {
  const el = document.getElementById(id);
  if (el && window.bootstrap) window.bootstrap.Collapse.getOrCreateInstance(el, { toggle: false }).show();
}
