import { useEffect, useState } from 'preact/hooks';

// Chromium offers installation once per page load, through an event that arrives
// whether or not the settings menu is open. This module is in app.js's static import
// graph, so it is listening before the page finishes loading, and it keeps the offer.
let offer = null;
let installed = window.matchMedia('(display-mode: standalone)').matches;

const listeners = new Set();
function notify() { listeners.forEach((fn) => fn()); }

window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault(); // the settings menu's item is the offer, not a banner over the page
  offer = e;
  notify();
});

window.addEventListener('appinstalled', () => {
  offer = null;
  installed = true;
  notify();
});

// `installed`: running as the app, or installed during this page load.
// `install()`: opens the browser's own dialog and answers true, or answers false when
// the browser has made no offer and the user has to go through its menu.
export function useInstall() {
  const [, setTick] = useState(0);
  useEffect(() => {
    const fn = () => setTick((n) => n + 1);
    listeners.add(fn);
    return () => listeners.delete(fn);
  }, []);
  return { installed, install };
}

function install() {
  if (!offer) return false;
  offer.prompt();
  offer = null; // an offer opens one dialog; the browser sends another if it is dismissed
  return true;
}
