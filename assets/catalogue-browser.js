(() => {
  'use strict';
  const root = document.querySelector('.paper-browser');
  if (!root) return;
  const data = JSON.parse(document.getElementById('catalogue-data').textContent);
  const results = document.getElementById('catalogue-results');
  const search = document.getElementById('paper-search');
  const sort = document.getElementById('catalogue-sort');
  const subjectSelect = document.getElementById('catalogue-subject');
  const summaries = document.getElementById('show-summaries');
  const clear = document.getElementById('clear-search');
  const links = Array.from(root.querySelectorAll('[data-field]'));
  const sections = Array.from(results.querySelectorAll('[data-field-section]'));
  const archiveSections = Array.from(results.querySelectorAll('[data-archive]'));
  const fieldNames = {...data.legacyFields, ...Object.fromEntries(data.fields.map(f => [f.id, f.label]))};
  const curveSubjects = new Set(data.curveSubjects);
  const curveReading = document.getElementById('curve-reading');
  // These older links can span several of today's subjects.
  const legacyOption = new Option();
  const monthFormat = new Intl.DateTimeFormat('en-GB', {month: 'short', year: 'numeric', timeZone: 'UTC'});
  const dayFormat = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'});
  function formatDate(value) {
    if (value.length === 4) return value;
    const format = value.length === 7 ? monthFormat : dayFormat;
    return format.format(new Date(value));
  }
  // Use the same vocabulary for the index and the query. Expand whole words
  // only, so e.g. PT does not match the middle of "asymptotic".
  const terms = {
    hym: 'hermitian yang mills', he: 'hermitian einstein', gw: 'gromov witten',
    pt: 'stable pair', cy: 'calabi yau', af: 'atiyah floer', hn: 'harder narasimhan',
    hrp: 'hierarchical risk parity', llv: 'looijenga lunts verbitsky',
    ai: 'artificial intelligence', ml: 'machine learning',
    llm: 'large language model', llms: 'large language model',
  };
  const normalize = text => text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[‐‑‒–—−-]/g, ' ')
    .replace(/\b[a-z]+\b/g, word => Object.hasOwn(terms, word) ? terms[word] : word)
    .replace(/\blanguage models\b/g, 'language model')
    .replace(/\bm\s+theory\b/g, 'm_theory')
    // Keep this phrase together. "Stable factors" and "pairwise" can occur
    // in the same bundle abstract without any connection to stable pairs.
    .replace(/\b(?:pandharipande thomas|stable pairs?)(?: theory)?\b/g, 'stable_pair');

  // Match a pasted reference against its own archive. Historical Zenodo
  // editions are searchable even after the reading link moves to arXiv.
  function reference(query) {
    const value = query.toLowerCase().trim().replace(/[.,;)]+$/, '');
    const doi = value.match(/^(?:doi:\s*|https?:\/\/(?:dx\.)?doi\.org\/|https?:\/\/zenodo\.org\/doi\/)?(10\.\d+\/[\w.]+)$/);
    if (doi) return doi[1];
    const arxiv = value.match(/^(?:arxiv:?\s*|https?:\/\/arxiv\.org\/(?:abs|pdf)\/)?(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?$/);
    if (arxiv) return '10.48550/arxiv.' + arxiv[1];
    const zenodo = value.match(/^(?:zenodo:?\s*|https?:\/\/zenodo\.org\/records?\/)(\d+)\/?$/);
    if (zenodo) return '10.5281/zenodo.' + zenodo[1];
    const ssrn = value.match(/^(?:ssrn:?\s*|https?:\/\/papers\.ssrn\.com\/sol3\/papers\.cfm\?abstract_id=)(\d+)$/);
    return ssrn ? '10.2139/ssrn.' + ssrn[1] : null;
  }
  let field = 'all';
  const records = data.papers.map((paper, index) => {
    const row = document.getElementById(paper.anchor);
    const note = row.querySelector('.entry-note');
    const container = row.parentElement;
    const dois = paper.dois.map(doi => doi.toLowerCase());
    // Keep archive-name searches scoped to the displayed archive, while
    // allowing a bare record number to find any edition.
    const numbers = dois.map(doi => doi.replace(/^.*?\/[a-z]+\./, ''));
    const text = normalize([paper.title, paper.full_title, paper.series, fieldNames[paper.field],
      fieldNames[paper.program], note.textContent, paper.topics, ...numbers].join(' '));
    const meta = document.createElement('div');
    meta.className = 'record-meta';
    const time = document.createElement('time');
    meta.append(time);
    if (paper.status !== 'Preprint') {
      const status = document.createElement('span');
      status.className = 'revision-status';
      status.textContent = paper.status;
      meta.append(status);
    }
    const subject = document.createElement('span');
    subject.textContent = '· ' + fieldNames[paper.field];
    subject.hidden = true;
    meta.append(subject);
    const actions = document.createElement('div');
    actions.className = 'record-actions';
    const read = document.createElement('a');
    read.href = paper.read_url;
    read.textContent = paper.read_label + ' ↗';
    read.setAttribute('aria-label', paper.read_label + ': ' + paper.title);
    actions.append(read);
    const detail = document.createElement('details');
    detail.className = 'paper-summary';
    const summary = document.createElement('summary');
    summary.textContent = 'Summary & links';
    detail.append(summary, note);
    row.append(meta, actions, detail);
    return {...paper, dois, row, container, text, index, detail, subject, time};
  });
  const flat = document.createElement('ul');
  flat.className = 'entries';
  flat.hidden = true;
  results.append(flat);

  function stateFromUrl() {
    const params = new URLSearchParams(location.search);
    const subject = params.get('subject');
    field = Object.hasOwn(fieldNames, subject) ? subject : 'all';
    search.value = params.get('q') || '';
    sort.value = params.get('sort') || 'programme';
    if (sort.selectedIndex < 0) sort.value = 'programme';
  }
  function updateUrl(push) {
    const url = new URL(location.href);
    url.search = '';
    if (field !== 'all') url.searchParams.set('subject', field);
    if (search.value.trim()) url.searchParams.set('q', search.value.trim());
    if (sort.value !== 'programme') url.searchParams.set('sort', sort.value);
    url.hash = '';
    history[push ? 'pushState' : 'replaceState']({}, '', url);
  }
  function render(changeUrl = false, push = false) {
    const byArchive = sort.value === 'archive';
    const byOriginalDate = byArchive || sort.value === 'original';
    const dateKey = byOriginalDate ? 'publication_date' : 'date';
    // Require whole words for short alphabetic queries. Keep partial matches
    // for longer words, so typing the beginning of a title still works.
    const tokens = normalize(search.value.trim()).split(/\s+/).filter(Boolean);
    const matches = tokens.map(token => {
      if (/^[a-z]{1,2}$/.test(token)) {
        const word = new RegExp('\\b' + token + '\\b');
        return text => word.test(text);
      }
      return text => text.includes(token);
    });
    const doi = reference(search.value);
    // The original curve-counting view includes papers from both Calabi–Yau and Physics.
    const allCurves = field === 'curve-counting';
    curveReading.hidden = !allCurves && !curveSubjects.has(field);
    const visible = records.filter(p => (field === 'all' || p.field === field || p.program === field
      || (allCurves && curveSubjects.has(p.field)))
      && (doi ? p.dois.includes(doi) : matches.every(match => match(p.text))));
    const shown = new Set(visible);
    for (const paper of records) {
      paper.container.append(paper.row);
      paper.row.hidden = !shown.has(paper);
      paper.subject.hidden = sort.value === 'programme';
      paper.time.dateTime = paper[dateKey];
      const prefix = byOriginalDate ? 'Original ' : (paper.revised ? 'Revised ' : '');
      paper.time.textContent = prefix + formatDate(paper[dateKey]);
    }
    flat.hidden = sort.value === 'programme' || byArchive || !visible.length;
    if (sort.value === 'programme') {
      for (const section of sections) {
        section.hidden = !visible.some(p => p.field === section.dataset.fieldSection);
        for (const list of section.querySelectorAll('.entries')) {
          const hasRows = Array.from(list.children).some(row => !row.hidden);
          list.hidden = !hasRows;
          if (list.previousElementSibling?.classList.contains('series-heading')) list.previousElementSibling.hidden = !hasRows;
        }
      }
    } else {
      if (sort.value === 'title') {
        visible.sort((a, b) => a.title.localeCompare(b.title));
      } else {
        visible.sort((a, b) => b[dateKey].localeCompare(a[dateKey]) || a.index - b.index);
      }
      if (!flat.hidden) flat.replaceChildren(...visible.map(p => p.row));
      for (const section of sections) section.hidden = true;
    }
    for (const section of archiveSections) {
      const papers = byArchive ? visible.filter(p => p.archive === section.dataset.archive) : [];
      section.hidden = !papers.length;
      if (papers.length) section.querySelector('.entries').append(...papers.map(p => p.row));
    }
    for (const link of links) {
      if (link.dataset.field === field) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    const scope = field === 'all' ? 'All subjects' : fieldNames[field];
    if (Object.hasOwn(data.legacyFields, field)) {
      legacyOption.value = field;
      legacyOption.textContent = scope;
      if (!legacyOption.isConnected) subjectSelect.add(legacyOption);
    } else {
      legacyOption.remove();
    }
    subjectSelect.value = field;
    document.getElementById('catalogue-selection').textContent = subjectSelect.selectedOptions[0].textContent;
    document.getElementById('catalogue-count').textContent = `${scope} · ${visible.length} ${visible.length === 1 ? 'paper' : 'papers'}${tokens.length ? ' matching your search' : ''}`;
    document.getElementById('catalogue-empty').hidden = !!visible.length;
    clear.hidden = !search.value;
    if (changeUrl) updateUrl(push);
  }
  function revealHash() {
    const anchor = decodeURIComponent(location.hash.slice(1));
    if (!anchor) return;
    const target = document.getElementById(anchor);
    const section = target?.closest('[data-field-section]');
    const paper = records.find(record => record.anchor === anchor);
    if (!section && !paper) return;
    const oldField = anchor.replace(/^field-/, '');
    field = paper ? paper.field : section.dataset.fieldSection;
    if (Object.hasOwn(data.legacyFields, oldField)) field = oldField;
    search.value = '';
    sort.value = 'programme';
    render();
    requestAnimationFrame(() => target.scrollIntoView({block:'start'}));
  }
  function showSubject(value) {
    field = value;
    render(true, true);
    const controls = root.querySelector('.catalogue-tools');
    if (controls.getBoundingClientRect().top < 0) controls.scrollIntoView({block:'start'});
  }
  links.forEach(link => link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    showSubject(link.dataset.field);
  }));
  search.addEventListener('input', () => render(true));
  subjectSelect.addEventListener('change', () => showSubject(subjectSelect.value));
  sort.addEventListener('change', () => render(true));
  summaries.addEventListener('change', () => records.forEach(p => { p.detail.open = summaries.checked; }));
  clear.addEventListener('click', () => { search.value=''; render(true); search.focus(); });
  document.getElementById('reset-catalogue').addEventListener('click', () => {
    field='all'; search.value=''; sort.value='programme'; render(true, true); search.focus();
  });
  window.addEventListener('popstate', () => {stateFromUrl(); render(); revealHash();});
  window.addEventListener('hashchange', revealHash);
  root.classList.add('is-enhanced');
  root.querySelector('.catalogue-tools').hidden = false;
  stateFromUrl();
  render();
  revealHash();
})();
