(() => {
  const KEY = 'interview-tenses-done-v1';
  const PASS_RATIO = 0.8;
  const Sync = createSync('tenses-progress.json', 'interview-tenses-dirty');
  const tenses = window.TENSES;

  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };

  let done = load();
  let current = tenses[0].id;

  function load() {
    try {
      return new Set(JSON.parse(localStorage.getItem(KEY) || '[]'));
    } catch {
      return new Set();
    }
  }
  function save() {
    try {
      localStorage.setItem(KEY, JSON.stringify([...done]));
    } catch {
      // storage unavailable: progress lasts for this page view only
    }
  }
  function persist() {
    save();
    Sync.push([...done]);
  }

  // Compare answers ignoring case, spacing, final punctuation and common contractions.
  const norm = s => s.toLowerCase().replace(/[’‘]/g, "'")
    .replace(/won't/g, 'will not').replace(/n't/g, ' not').replace(/'ll/g, ' will')
    .replace(/'m/g, ' am').replace(/'re/g, ' are').replace(/'ve/g, ' have')
    .replace(/\s+/g, ' ').trim().replace(/[.!?]+$/, '').trim();
  const isCorrect = (ex, value) => ex.a.some(a => norm(a) === norm(value));

  const countDone = t => t.exercises.filter(x => done.has(x.id)).length;
  const mastered = t => countDone(t) / t.exercises.length >= PASS_RATIO;

  function renderTabs() {
    const tabs = $('tabs');
    tabs.replaceChildren();
    tenses.forEach(t => {
      const b = el('button', (t.id === current ? 'on ' : '') + (mastered(t) ? 'mastered' : ''), t.name);
      b.append(el('span', 'n', `${countDone(t)}/${t.exercises.length}`));
      b.onclick = () => { current = t.id; render(); };
      tabs.append(b);
    });
  }

  function updateOverall() {
    const total = tenses.reduce((n, t) => n + t.exercises.length, 0);
    const k = tenses.reduce((n, t) => n + countDone(t), 0);
    $('overall-done').textContent = k;
    $('overall-total').textContent = total;
    $('overall-pct').textContent = `(${Math.round((k / total) * 100)}%)`;
    $('overall-bar').style.width = `${(k / total) * 100}%`;
  }

  function section(title, node) {
    const wrap = el('div');
    wrap.append(el('h3', '', title), node);
    return wrap;
  }
  const listOf = (tag, items, fn) => {
    const l = el(tag);
    items.forEach(i => { const li = el('li'); fn(li, i); l.append(li); });
    return l;
  };
  function table(head, rows) {
    const wrap = el('div', 'tbl');
    const t = el('table', 't');
    const tr = el('tr');
    head.forEach(h => tr.append(el('th', '', h)));
    t.append(tr);
    rows.forEach(r => { const row = el('tr'); r.forEach(c => row.append(el('td', '', c))); t.append(row); });
    wrap.append(t);
    return wrap;
  }

  function renderLesson(t) {
    const card = el('div', 'card');
    card.append(el('h2', '', t.name), el('p', 'vi', t.vi), el('p', '', t.summary));
    if (t.compare) card.append(section('Bảng so sánh', table(['Thì', 'Dùng khi', 'Dấu hiệu', 'Ví dụ'], t.compare)));
    if (t.formula) card.append(section('Công thức', table(['Dạng', 'Cấu trúc', 'Ví dụ'], t.formula)));
    if (t.uses) card.append(section('Cách dùng', listOf('ol', t.uses, (li, u) => {
      li.append(u.t + '. ', el('em', '', u.ex));
    })));
    if (t.signals) {
      const chips = el('div', 'chips');
      t.signals.forEach(s => chips.append(el('span', 'chip', s)));
      card.append(section('Dấu hiệu nhận biết', chips));
    }
    if (t.rules) card.append(section('Quy tắc cần nhớ', listOf('ul', t.rules, (li, r) => { li.textContent = r; })));
    if (t.mistakes) {
      const box = el('div');
      t.mistakes.forEach(m => {
        const row = el('div', 'pair');
        row.append(el('span', 'x', '✗ ' + m.wrong), el('span', 'v', '✓ ' + m.right));
        box.append(row);
      });
      card.append(section('Lỗi hay gặp', box));
    }
    if (t.examples) {
      const box = el('div');
      t.examples.forEach(([en, vi]) => { box.append(el('div', 'ex-en', en), el('div', 'ex-vi', vi)); });
      card.append(section('Ví dụ trong công việc của bạn', box));
    }
    $('lesson').replaceChildren(card);
  }

  function exerciseCard(t, ex, index) {
    const box = el('div', 'ex');
    const body = el('div', 'ex-body');
    const fb = el('div', 'fb');
    box.append(el('div', 'ex-n', `${index + 1}.`), body);
    const isChoice = Array.isArray(ex.o);
    const answerText = isChoice ? ex.o[ex.a] : ex.a[0];
    let input = null;
    let optBtns = [];

    const lock = chosen => {
      if (input) input.disabled = true;
      optBtns.forEach((b, i) => {
        b.disabled = true;
        if (i === ex.a) b.classList.add('right');
        else if (i === chosen) b.classList.add('sel');
      });
    };

    const show = (ok, chosen, fromSaved) => {
      lock(chosen);
      box.classList.add(ok ? 'ok' : 'bad');
      fb.replaceChildren(el('span', 'res', ok ? '✓ Chính xác. ' : `✗ Chưa đúng. Đáp án: ${answerText}. `), ex.e);
      const retry = el('button', 'retry', 'Làm lại');
      retry.onclick = () => box.replaceWith(exerciseCard(t, ex, index));
      fb.append(el('br'), retry);
      if (fromSaved) return;
      ok ? done.add(ex.id) : done.delete(ex.id);
      persist();
      renderTabs();
      updateOverall();
      updateScore(t);
    };

    if (isChoice) {
      body.append(el('div', 'q', ex.q));
      const opts = el('div', 'opts');
      optBtns = ex.o.map((text, i) => {
        const b = el('button', 'opt', text);
        b.onclick = () => show(i === ex.a, i, false);
        opts.append(b);
        return b;
      });
      body.append(opts);
    } else {
      const [pre, post = ''] = ex.q.split('___');
      const line = el('div', 'q');
      input = el('input');
      input.type = 'text';
      input.autocomplete = 'off';
      input.spellcheck = false;
      input.setAttribute('aria-label', 'Đáp án');
      const btn = el('button', 'check-btn', 'Kiểm tra');
      const check = () => { if (input.value.trim() && !input.disabled) show(isCorrect(ex, input.value), -1, false); };
      btn.onclick = check;
      input.onkeydown = e => { if (e.key === 'Enter') check(); };
      line.append(pre, input, post, btn);
      body.append(line);
    }
    body.append(fb);

    if (done.has(ex.id)) {
      if (input) input.value = ex.a[0];
      show(true, isChoice ? ex.a : -1, true);
    }
    return box;
  }

  function updateScore(t) {
    const s = $('score');
    if (!s) return;
    s.textContent = `${countDone(t)} / ${t.exercises.length} đúng` + (mastered(t) ? ' · đã nắm chắc' : ` · cần ≥ ${Math.ceil(t.exercises.length * PASS_RATIO)}`);
    s.classList.toggle('pass', mastered(t));
  }

  function renderExercises(t) {
    const root = $('exercises');
    root.replaceChildren();
    const head = el('div', 'ex-head');
    head.append(el('h2', '', 'Bài tập'));
    const right = el('div');
    const score = el('span', 'score');
    score.id = 'score';
    const redo = el('button', 'redo-all', 'Làm lại cả bài');
    redo.onclick = () => {
      if (!confirm('Xóa kết quả của bài này và làm lại từ đầu?')) return;
      t.exercises.forEach(x => done.delete(x.id));
      persist();
      render();
    };
    right.append(score, redo);
    head.append(right);
    root.append(head);
    t.exercises.forEach((ex, i) => root.append(exerciseCard(t, ex, i)));
    updateScore(t);
  }

  function render() {
    const t = tenses.find(x => x.id === current);
    renderTabs();
    renderLesson(t);
    renderExercises(t);
    updateOverall();
  }

  // Remote wins; if this device has unsynced answers, keep them too and push the union.
  async function pullRemote() {
    const remote = await Sync.pull();
    if (!remote) return;
    if (Sync.isDirty()) {
      remote.forEach(k => done.add(k));
      persist();
    } else {
      done = new Set(remote);
      save();
    }
    render();
  }

  mountSyncUi(Sync, {
    statusEl: $('sync-status'),
    buttonEl: $('sync'),
    onConnect: () => {
      if (done.size) Sync.markDirty();
      pullRemote();
    },
  });

  render();
  pullRemote();
})();
