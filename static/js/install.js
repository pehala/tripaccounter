import { useEffect, useState } from 'preact/hooks';

// Chromium offers installation once per page load, through an event that arrives
// whether or not the settings menu is open. This module is in app.js's static import
// graph, so it is listening before the page finishes loading, and it keeps the offer.
let offer = null;
let installed = window.matchMedia('(display-mode: standalone)').matches;

// Browsers that install from their own menu without ever making an offer: any on Android
// or iOS (an iPad reports itself as a Mac with a touch screen), and Safari on macOS.
const ua = navigator.userAgent;
const manual = /Android|iPhone|iPad|iPod/.test(ua)
  || (/Macintosh/.test(ua) && (navigator.maxTouchPoints > 1 || /Version\/.*Safari/.test(ua)));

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

// `installable`: not already the app, and there is an offer or a menu to install from.
// `install()`: opens the browser's own dialog and answers true, or answers false when
// the browser has made no offer and the user has to go through its menu.
export function useInstall() {
  const [, setTick] = useState(0);
  useEffect(() => {
    const fn = () => setTick((n) => n + 1);
    listeners.add(fn);
    return () => listeners.delete(fn);
  }, []);
  return { installable: !installed && (offer !== null || manual), install };
}

function install() {
  if (!offer) return false;
  offer.prompt();
  offer = null; // an offer opens one dialog; the browser sends another if it is dismissed
  notify();
  return true;
}
