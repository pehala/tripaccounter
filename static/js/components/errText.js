import { t } from '../i18n/index.js';
import { fmtParams } from '../fmt.js';
import { pushFlash } from './Flash.js';

export function errText(err, locale) {
  return t('err.' + err.code, fmtParams(err.params, locale));
}

// Failures someone has to look into: their message names the request, so it stays until
// closed and can be copied.
const NEEDS_DEBUGGING = new Set(['internal_error', 'bad_response', 'unreachable']);

export function flashError(err, locale) {
  pushFlash(errText(err, locale), { sticky: NEEDS_DEBUGGING.has(err.code) });
}

// Flash what has no input to sit under — `fields.id`, or an error with no fields —
// and return the remaining field errors, keyed by field.
export function routeError(err, locale) {
  const { id, ...rest } = err.fields || {};
  if (id) flashError(id, locale);
  else if (!Object.keys(rest).length) flashError(err, locale);
  return rest;
}
