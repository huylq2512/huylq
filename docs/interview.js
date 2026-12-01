(() => {
  const questions = [...document.querySelectorAll('.question')];
  const chapters = [...document.querySelectorAll('.chapter')];
  const input = document.querySelector('#search');
  const status = document.querySelector('#result-status');
  const normalize = value => value.toLocaleLowerCase('vi').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
  const textIndex = new Map(questions.map(q => [q, normalize(q.textContent)]));
  const initialOpen = new Map(questions.map(q => [q, q.open]));
  let searching = false;
  document.querySelectorAll('table').forEach(table => {
    const wrapper = document.createElement('div');
    wrapper.className = 'table-wrap';
    wrapper.tabIndex = 0;
    wrapper.setAttribute('role', 'region');
    wrapper.setAttribute('aria-label', 'Bảng nội dung, có thể cuộn ngang');
    table.before(wrapper); wrapper.append(table);
  });
  function filter() {
    const term = normalize(input.value.trim());
    if (term && !searching) questions.forEach(q => initialOpen.set(q, q.open));
    let count = 0;
    questions.forEach(q => {
      const match = !term || textIndex.get(q).includes(term);
      q.hidden = !match;
      if (term) q.open = match;
      else if (searching) q.open = initialOpen.get(q);
      if (match) count++;
    });
    chapters.forEach(chapter => {
      const items = [...chapter.querySelectorAll('.question')];
      chapter.hidden = term ? (items.length ? items.every(q => q.hidden) : !normalize(chapter.textContent).includes(term)) : false;
    });
    document.querySelector('#empty').hidden = chapters.some(c => !c.hidden);
    status.textContent = term ? `${count} / ${questions.length} câu hỏi phù hợp · Tìm trong cả tiếng Anh và tiếng Việt.` : `${questions.length} câu hỏi · Bấm vào câu hỏi để mở câu trả lời.`;
    searching = Boolean(term);
  }
  let timer;
  input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(filter, 120); });
  document.querySelectorAll('[data-lang]').forEach(button => button.addEventListener('click', () => {
    document.body.dataset.language = button.dataset.lang;
    document.querySelectorAll('[data-lang]').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
  }));
  document.querySelector('#expand').addEventListener('click', () => questions.filter(q => !q.hidden).forEach(q => q.open = true));
  document.querySelector('#collapse').addEventListener('click', () => questions.forEach(q => q.open = false));
  document.querySelector('#chapter-select').addEventListener('change', event => {
    if (!event.target.value) return;
    navigate(`#${event.target.value}`);
  });
  function navigate(hash) {
    const target = document.getElementById(decodeURIComponent(hash.slice(1)));
    if (!target) return;
    if (searching || input.value) { input.value = ''; filter(); }
    if (target.classList.contains('question')) target.open = true;
    const chapter = target.closest('.chapter');
    document.querySelectorAll('[data-nav]').forEach(a => {
      const active = a.dataset.nav === (chapter?.id || target.id);
      a.classList.toggle('active', active);
      if (active) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
    });
    target.scrollIntoView({ block: 'start' });
    history.replaceState(null, '', hash);
  }
  document.querySelectorAll('a[href^="#"]').forEach(a => a.addEventListener('click', event => {
    if (a.classList.contains('skip')) return;
    event.preventDefault(); navigate(a.getAttribute('href'));
  }));
  let printState;
  window.addEventListener('beforeprint', () => {
    printState = questions.map(q => q.open);
    questions.forEach(q => q.open = true);
  });
  window.addEventListener('afterprint', () => {
    if (printState) questions.forEach((q, i) => q.open = printState[i]);
    printState = null;
  });
  document.querySelector('#print').addEventListener('click', () => window.print());
  window.addEventListener('hashchange', () => { if (location.hash) navigate(location.hash); });
  if (location.hash) navigate(location.hash);
})();
