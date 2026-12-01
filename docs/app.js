(() => {
  const KEY = 'interview-vocab-known-v1';
  const groups = window.VOCAB.map(g => ({
    id: g.id,
    name: g.name,
    words: g.words.map(line => {
      const i = line.indexOf('|');
      const word = line.slice(0, i);
      return { key: `${g.id}|${word}`, word, meaning: line.slice(i + 1) };
    }),
  }));
  const total = groups.reduce((n, g) => n + g.words.length, 0);

  let known = load();
  let filter = 'all';
  let query = '';
  let activeGroup = 'all';

  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };

  function load() {
    try {
      return new Set(JSON.parse(localStorage.getItem(KEY) || '[]'));
    } catch {
      return new Set();
    }
  }

  function save() {
    try {
      localStorage.setItem(KEY, JSON.stringify([...known]));
    } catch {
      // storage unavailable (private mode): progress lasts for this page view only
    }
  }

  function persist() {
    save();
    Sync.push([...known]);
  }

  function visible(w) {
    const isKnown = known.has(w.key);
    if (filter === 'todo' && isKnown) return false;
    if (filter === 'done' && !isKnown) return false;
    if (!query) return true;
    return w.word.toLowerCase().includes(query) || w.meaning.toLowerCase().includes(query);
  }

  function renderTabs() {
    const tabs = $('tabs');
    tabs.replaceChildren();
    [{ id: 'all', name: 'Tất cả' }, ...groups].forEach(g => {
      const b = el('button', g.id === activeGroup ? 'on' : '', g.name);
      b.onclick = () => { activeGroup = g.id; renderTabs(); renderGroups(); };
      tabs.append(b);
    });
  }

  function renderGroups() {
    const root = $('groups');
    root.replaceChildren();
    let shown = 0;
    groups.filter(g => activeGroup === 'all' || g.id === activeGroup).forEach(g => {
      const words = g.words.filter(visible);
      if (!words.length) return;
      shown += words.length;
      const sec = el('div', 'group');
      sec.dataset.group = g.id;
      const h = el('h2', '', g.name);
      h.append(el('small', '', ''));
      sec.append(h);
      const grid = el('div', 'grid');
      words.forEach(w => {
        const c = el('div', 'cell' + (known.has(w.key) ? ' known' : ''));
        c.tabIndex = 0;
        c.setAttribute('role', 'button');
        c.dataset.key = w.key;
        const eye = el('button', 'eye', 'nghĩa');
        eye.type = 'button';
        eye.title = 'Xem nghĩa của từ này';
        c.append(el('span', 'w', w.word), el('span', 'mean', w.meaning), eye);
        grid.append(c);
      });
      sec.append(grid);
      root.append(sec);
    });
    if (!shown) root.append(el('div', 'empty', 'Không có từ nào khớp.'));
    updateStats();
  }

  function updateStats() {
    const count = list => list.filter(w => known.has(w.key)).length;
    const k = count(groups.flatMap(g => g.words));
    $('overall-known').textContent = k;
    $('overall-total').textContent = total;
    $('overall-pct').textContent = `(${Math.round((k / total) * 100)}%)`;
    $('overall-bar').style.width = `${(k / total) * 100}%`;
    document.querySelectorAll('.group').forEach(sec => {
      const g = groups.find(x => x.id === sec.dataset.group);
      sec.querySelector('h2 small').textContent = `${count(g.words)} / ${g.words.length}`;
    });
  }

  function toggleKnown(c) {
    const key = c.dataset.key;
    const nowKnown = !known.has(key);
    nowKnown ? known.add(key) : known.delete(key);
    persist();
    if (filter === 'all') {
      c.classList.toggle('known', nowKnown);
      updateStats();
    } else {
      renderGroups();
    }
  }

  $('groups').addEventListener('click', e => {
    const c = e.target.closest('.cell');
    if (!c) return;
    if (e.target.closest('.eye')) c.classList.toggle('show');
    else toggleKnown(c);
  });

  $('groups').addEventListener('keydown', e => {
    if (e.target.classList.contains('cell') && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault();
      toggleKnown(e.target);
    }
  });

  $('filter').addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    filter = b.dataset.f;
    document.querySelectorAll('#filter button').forEach(x => x.classList.toggle('on', x === b));
    renderGroups();
  });

  $('search').addEventListener('input', e => { query = e.target.value.trim().toLowerCase(); renderGroups(); });
  $('show-meaning').addEventListener('change', e => document.body.classList.toggle('meaning', e.target.checked));

  $('export').onclick = () => {
    const blob = new Blob([JSON.stringify([...known], null, 1)], { type: 'application/json' });
    const a = el('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'vocab-progress.json';
    a.click();
    URL.revokeObjectURL(a.href);
  };
  $('import').onclick = () => $('import-file').click();
  $('import-file').onchange = async e => {
    const f = e.target.files[0];
    e.target.value = '';
    if (!f) return;
    try {
      const data = JSON.parse(await f.text());
      if (!Array.isArray(data)) throw new Error('bad format');
      known = new Set(data.filter(x => typeof x === 'string'));
      persist();
      renderGroups();
    } catch {
      alert('File không hợp lệ.');
    }
  };
  $('reset').onclick = () => {
    if (!confirm('Xóa toàn bộ tiến độ đã tích?')) return;
    known.clear();
    persist();
    renderGroups();
  };

  const STATUS = {
    local: 'Chỉ lưu trên máy này',
    loading: 'Đang tải từ GitHub…',
    pending: 'Chờ lưu…',
    saving: 'Đang lưu lên GitHub…',
    synced: '✓ Đã đồng bộ GitHub',
    error: 'Lỗi đồng bộ',
  };
  Sync.onStatus((state, msg) => {
    const s = $('sync-status');
    s.textContent = STATUS[state] + (state === 'error' && msg ? ` (${msg})` : '');
    s.classList.toggle('error', state === 'error');
  });

  const dialog = $('sync-dialog');
  $('sync').onclick = () => { $('token-input').value = ''; dialog.showModal(); };
  $('token-save').onclick = () => {
    const t = $('token-input').value.trim();
    if (!t) return;
    Sync.setToken(t);
    if (known.size) Sync.markDirty(); // first connect: merge this device's ticks instead of overwriting them
    pullRemote();
  };
  $('token-clear').onclick = () => Sync.clearToken();

  // Remote wins; if this device has unsynced ticks, keep them too and push the union.
  async function pullRemote() {
    const remote = await Sync.pull();
    if (!remote) return;
    if (Sync.isDirty()) {
      remote.forEach(k => known.add(k));
      persist();
    } else {
      known = new Set(remote);
      save();
    }
    renderGroups();
  }

  renderTabs();
  renderGroups();
  pullRemote();
})();
