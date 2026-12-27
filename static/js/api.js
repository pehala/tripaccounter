const BASE = '/api/v1';

// Beside the server's own codes, two of ours: `bad_response` for an answer that is not the
// API's (a proxy's HTML page), `unreachable` for none at all. A failure that needs debugging
// carries `request` and `status` in its params, so its message can name them.
async function toApiError(res, request) {
  let body = null;
  try { body = await res.json(); } catch { /* non-JSON (e.g. 502 with an HTML body) */ }
  const error = body && body.error;
  if (!error?.code) return badResponse(res, request);
  const params = error.params || {};
  return {
    status: res.status,
    code: error.code,
    params: res.status >= 500 ? { ...params, request, status: res.status } : params,
    fields: error.fields || {},
  };
}

function badResponse(res, request) {
  return { status: res.status, code: 'bad_response', params: { request, status: res.status }, fields: {} };
}

async function request(method, path, body) {
  const name = `${method} ${BASE}${path}`;
  let res;
  try {
    res = await fetch(BASE + path, {
      method,
      headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw { status: 0, code: 'unreachable', params: { request: name }, fields: {} };
  }
  if (!res.ok) throw await toApiError(res, name);
  if (res.status === 204) return null;
  try { return await res.json(); } catch { throw badResponse(res, name); }
}

export const api = {
  get: (path) => request('GET', path),
  post: (path, body) => request('POST', path, body),
  patch: (path, body) => request('PATCH', path, body),
  put: (path, body) => request('PUT', path, body),
  del: (path) => request('DELETE', path),
};

// Runs a write, returns the error object on failure (or null on success) so a
// caller can decide field-level vs. flash handling without a try/catch of its own.
export async function attempt(promise) {
  try {
    await promise;
    return null;
  } catch (err) {
    return err;
  }
}
