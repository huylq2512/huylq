// Stores a page's progress as a JSON file on the `progress` branch via the GitHub Contents API.
// The branch is separate from `main`, so saving never triggers a Pages rebuild.
// Each page passes its own file path and dirty flag; the access token is shared across pages.
window.createSync = (PATH, DIRTY_KEY) => {
  const OWNER = 'huylq2512', REPO = 'huylq', BRANCH = 'progress';
  const API = `https://api.github.com/repos/${OWNER}/${REPO}/contents/${PATH}`;
  const TOKEN_KEY = 'interview-vocab-gh-token';
  const DEBOUNCE_MS = 1500;

  let sha = null;
  let timer = null;
  let latest = null;
  let saving = false;
  let statusCb = () => {};

  const store = {
    get: k => { try { return localStorage.getItem(k); } catch { return null; } },
    set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* storage unavailable */ } },
    del: k => { try { localStorage.removeItem(k); } catch { /* storage unavailable */ } },
  };

  const enabled = () => !!store.get(TOKEN_KEY);
  const status = (state, msg) => statusCb(state, msg);

  const headers = () => ({
    Authorization: `Bearer ${store.get(TOKEN_KEY)}`,
    Accept: 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28',
  });

  const toB64 = text => {
    const bytes = new TextEncoder().encode(text);
    let bin = '';
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
    return btoa(bin);
  };
  const fromB64 = b64 => new TextDecoder().decode(Uint8Array.from(atob(b64.replace(/\s/g, '')), c => c.charCodeAt(0)));

  async function fetchRemote() {
    const res = await fetch(`${API}?ref=${BRANCH}&_=${Date.now()}`, { headers: headers(), cache: 'no-store' });
    if (res.status === 404) { sha = null; return []; }
    if (!res.ok) throw new Error(`GitHub ${res.status}`);
    const file = await res.json();
    sha = file.sha;
    const data = JSON.parse(fromB64(file.content));
    return Array.isArray(data.known) ? data.known.filter(x => typeof x === 'string') : [];
  }

  async function put(keys) {
    const body = {
      message: 'chore: update vocab progress',
      branch: BRANCH,
      content: toB64(JSON.stringify({ updated: new Date().toISOString(), count: keys.length, known: [...keys].sort() }, null, 1) + '\n'),
    };
    if (sha) body.sha = sha;
    const res = await fetch(API, { method: 'PUT', headers: headers(), body: JSON.stringify(body) });
    if (res.status === 409 || res.status === 422) return 'conflict';
    if (!res.ok) throw new Error(`GitHub ${res.status}`);
    sha = (await res.json()).content.sha;
    return 'ok';
  }

  async function flush() {
    if (saving || !latest) return;
    saving = true;
    status('saving');
    try {
      while (latest) {
        const keys = latest;
        latest = null;
        let result = await put(keys);
        if (result === 'conflict') {
          await fetchRemote();
          result = await put(keys);
        }
        if (result !== 'ok') throw new Error('conflict');
        if (!latest) store.del(DIRTY_KEY);
      }
      status('synced');
    } catch (err) {
      status('error', err.message);
    } finally {
      saving = false;
    }
  }

  return {
    enabled,
    isDirty: () => store.get(DIRTY_KEY) === '1',
    markDirty: () => store.set(DIRTY_KEY, '1'),
    onStatus: fn => { statusCb = fn; },
    setToken: t => { store.set(TOKEN_KEY, t.trim()); status('synced'); },
    clearToken: () => { store.del(TOKEN_KEY); sha = null; status('local'); },
    async pull() {
      if (!enabled()) { status('local'); return null; }
      status('loading');
      try {
        const keys = await fetchRemote();
        status('synced');
        return keys;
      } catch (err) {
        status('error', err.message);
        return null;
      }
    },
    push(keys) {
      if (!enabled()) return;
      store.set(DIRTY_KEY, '1');
      latest = [...keys];
      status('pending');
      clearTimeout(timer);
      timer = setTimeout(flush, DEBOUNCE_MS);
    },
  };
};
