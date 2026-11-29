/* Feature readiness renderer. Reads data.json (schema in the skill) and draws the page. */
(function () {
document.getElementById('app').innerHTML = `
<header class="band">
  <div class="wrap grid">
    <div>
      <div class="eyebrow"><img src="data:image/svg+xml;base64,PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0iVVRGLTgiPz4KPHN2ZyBpZD0iTGF5ZXJfMiIgZGF0YS1uYW1lPSJMYXllciAyIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMzgxLjYgNTc4LjEzIj4KICA8ZGVmcz4KICAgIDxzdHlsZT4KICAgICAgLmNscy0xIHsKICAgICAgICBmaWxsOiAjZmZmOwogICAgICB9CgogICAgICAuY2xzLTEsIC5jbHMtMiB7CiAgICAgICAgc3Ryb2tlLXdpZHRoOiAwcHg7CiAgICAgIH0KCiAgICAgIC5jbHMtMiB7CiAgICAgICAgZmlsbDogI2ZmNWE0ZDsKICAgICAgfQogICAgPC9zdHlsZT4KICA8L2RlZnM+CiAgPHBhdGggY2xhc3M9ImNscy0yIiBkPSJNNTYuNzksNjIuMTZ2NzMuNzVjMCwxMi40MywxMC40OCwzMC44MywyMS4xMiwzNy4xOWwxNDAuOCw4My40LDgyLjU0LTQ4LjkyTDU2Ljc5LDYyLjE2Wk0yMTguNzEsMzIyLjE5bC0xNDAuOTcsODMuNTdjLTEwLjY5LDYuMzYtMjEuMTgsMjQuNzQtMjEuMTgsMzcuMjF2NzMuMDZsMjQ0LjUzLTE0NC45Ny04Mi4zOC00OC44N2gwWk00Ny41Miw1NzguMTNjLTIzLjYsMC00Ny41Mi0xOC4yNS00Ny41Mi01My4ydi04MS45NWMwLTMyLjQ0LDIxLjA2LTY5LjI5LDQ4Ljk1LTg1Ljg0bDExNC4yOC02Ny43OC0xMTQuMTUtNjcuNjNDMjEuMjMsMjA1LjIuMjUsMTY4LjMyLjI1LDEzNS45MVY1My4xOUMuMjUsMTguMjUsMjQuMDcsMCw0Ny42NSwwYzEwLjEzLDAsMjAuMywyLjk5LDMwLjI2LDguOThsMjU4LjE1LDE1My41MmMxNy45OCwxMC42NywyOC4yNiwyNy4xNywyOC4yNiw0NS4wOHMtMTAuMzMsMzQuNDgtMjguMyw0NS4xNmwtNjEuODgsMzYuNjEsNjEuODIsMzYuNTljMTguMDMsMTAuNzEsMjguMzYsMjcuMTUsMjguMzYsNDUuMTJzLTEwLjMzLDM0LjQ1LTI4LjM2LDQ1LjA5bC0yNTguMjIsMTUzLjA2Yy05Ljk4LDUuOTUtMjAuMTIsOC45Mi0zMC4yMyw4LjkyIi8+CiAgPHBhdGggY2xhc3M9ImNscy0xIiBkPSJNNTU1LjE1LDM4NC45NWM3Ljg2LDE3LjQ2LDI2LjU1LDI5LjMzLDQ3LjM4LDI5LjMzLDM3Ljc4LDAsNjAuMzItMzAuNDcsNjAuMzItNzAuNDhzLTIyLjU1LTcxLjA1LTYwLjMyLTcxLjA1Yy0yMC4yOCwwLTM5LjUyLDEyLjQzLTQ3LjM4LDI5LjMzdjgyLjg4aDBaTTU1NS4xNSw0NjkuNTJoLTcwLjQ4VjEwMy4wMWg3MC40OHYxMzUuMzRjMTEuMy0xMy41MiwzNi4xMi0yNi41Niw2My4xNi0yNi41Niw3My4yOSwwLDExNC40Myw1OS44MiwxMTQuNDMsMTMyLjAxcy00MS4xNCwxMzEuMzYtMTE0LjQzLDEzMS4zNmMtMjcuMDQsMC01MS44Ni0xMi45OS02My4xNi0yNi40N3YyMC44NGgwWiIvPgogIDxwYXRoIGNsYXNzPSJjbHMtMSIgZD0iTTEwMzkuMiwyMTEuNzljNTEuODgsMCw4Mi44OSwzNi4xMiw4Mi44OSw5My4wNXYxNjQuNjloLTY5Ljk0di0xNDkuOThjMC0yNy4xLTExLjg0LTQ1LjEtMzYuMDctNDUuMS0xOC4wMywwLTM0LjQsMTEuMjQtMzguOTUsMzIuNjl2MTYyLjM5aC03MC40NXYtMTQ5Ljk4YzAtMjcuMS0xMS4yMS00NS4xLTM1LjQ3LTQ1LjEtMTguMDUsMC0zNC45OCwxMS4yNC0zOS41NiwzMi42OXYxNjIuMzloLTY5Ljg1di0yNTIuMDRoNjkuODV2MjAuODVjMTIuNDctMTUuNzUsMzUuNi0yNi41NSw2My44MS0yNi41NSwyOS44MiwwLDUzLjU3LDEzLjU5LDY3LjYsMzIuMTQsMTYuMzMtMTguMDMsNDAuNjItMzIuMTQsNzYuMTQtMzIuMTQiLz4KICA8cGF0aCBjbGFzcz0iY2xzLTEiIGQ9Ik0xMjcxLjA4LDIxMS43OWM2My4yMywwLDEwMy4yMywzNy4yNCwxMTAuNTIsOTAuNzloLTY4LjczYy00LTE5LjEzLTE5LjE1LTMwLjk4LTQxLjc5LTMwLjk4LTMyLjA0LDAtNTEuNzgsMjkuMzMtNTEuNzgsNzIuMnMxOS43NCw3MS42Miw1MS43OCw3MS42MmMyMi42NCwwLDM3Ljc5LTExLjksNDEuNzktMzAuOTdoNjguNzNjLTcuMjksNTQuMDQtNDcuMjksOTAuNzEtMTEwLjUyLDkwLjcxLTcxLjU1LDAtMTIxLjI0LTUzLjYyLTEyMS4yNC0xMzEuMzdzNDkuNjktMTMyLjAxLDEyMS4yNC0xMzIuMDEiLz4KPC9zdmc+" alt="BMC"><span id="eyebrow"></span></div>
      <h1 id="headline">Feature readiness</h1>
      <p class="lede" id="lede"></p>
      <div class="kpis" id="kpis"></div>
      <div class="stamp" id="stamp"></div>
    </div>
    <div class="pmchart" id="pmchart">
      <h2>Readiness by PM</h2>
      <p>Fewest ready first. Select a PM to filter the board.</p>
      <div class="pmrow pmhead" aria-hidden="true"><span>PM</span><span class="rd">Features ready</span><span class="av">Avg score</span></div>
      <div id="pmrows"></div>
      <div class="legend"><span><i style="background:#5cc98a"></i>Ready</span><span><i class="sw-empty"></i>Not ready</span></div>
    </div>
  </div>
</header>

<nav class="bar" aria-label="Filters">
  <div class="wrap">
    <label class="search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="q" type="search" placeholder="Search features, IDs, initiatives" aria-label="Search features"></label>
    <div class="seg" id="pmseg" role="group" aria-label="PM"></div>
    <select id="issue" aria-label="Filter by issue"></select>
    <select id="sort" aria-label="Sort">
      <option value="state">Sort: needs work first</option>
      <option value="low">Sort: lowest score</option>
      <option value="high">Sort: highest score</option>
      <option value="eng">Sort: lowest engineering review</option>
      <option value="id">Sort: feature ID</option>
    </select>
    <span class="count" id="count"></span>
    <button class="reset" id="reset" type="button">Clear filters</button>
    <button class="reset railtoggle" id="railtoggle" type="button" aria-expanded="false">Where points are lost</button>
  </div>
</nav>

<div class="wrap main">
  <aside class="rail" id="rail">
    <div class="box">
      <h2>Where points are lost</h2>
      <p>Share of features passing each check. Select one to see the features that miss it.</p>
      <div class="lost" id="lost"></div>
    </div>
    <div class="box">
      <h2>View</h2>
      <p id="viewnote">Open a feature to see its to-do list and engineering review preview.</p>
      <div class="tools"><button type="button" id="openall">Open all</button><button type="button" id="closeall">Close all</button><a href="#how" style="align-self:center;font-size:14px">How scoring works</a></div>
    </div>
  </aside>
  <main id="board" aria-live="polite"></main>
</div>

<section class="how" id="how">
  <div class="wrap">
    <h2>How scoring works</h2>
    <p>Each feature earns up to 100 points. Checks that don't apply are left out and the score is scaled to the points available.</p>
    <div class="weights">
      <div><b>40</b><strong>PRD</strong><span>Problem, persona, evidence, and scope at 10 each</span></div>
      <div><b>20</b><strong>Initiative</strong><span>The right initiative, under an open goal</span></div>
      <div><b>15</b><strong>Value</strong><span>1 to 5, feeds the 2x2</span></div>
      <div><b>10</b><strong>Name</strong><span>Meets the naming standard</span></div>
      <div><b>8</b><strong>Product area</strong><span>Selected on the feature</span></div>
      <div><b>7</b><strong>Master feature</strong><span>Links to no other initiative or goal</span></div>
    </div>
    <div class="rules">
      <div><strong>Ready</strong><p id="readyrule">The right initiative under an open goal, a PRD that states the problem, a Value, a product area, and a name that meets the standard.</p></div>
      <div><strong>PRD</strong><p>Each category is 10 if complete, 5 if partial, and 0 if missing. Evidence means named accounts, cases, blocked deals, or a competitive gap. Business value, metrics, and an out-of-scope list are not scored this round.</p></div>
      <div><strong>Internal</strong><p>Same checks, but the PRD counts problem and scope only. Customer-facing items typed Internal are flagged to change to Feature and scored as Features.</p></div>
      <div><strong>Feature name</strong><p><span id="namerule">10 points, all or nothing, and needed for Ready.</span> A name says what the user can do once the feature ships, in 2 to 6 words and at most 10, with no prefix that repeats a field, one capability, and no filler, status, or notes. A failing name gets a recommended name.</p></div>
      <div id="engrule"><strong>Engineering review preview</strong><p>Uses the engineering team's PRD quality guide and doesn't change the score. Intake counts 9 basics: problem, customer value, persona, success metrics, scope, numbered requirements, acceptance criteria, dependencies, and risks. Technical review readiness scores 8 weighted dimensions from 0 (missing) to 4 (strong) into a score out of 100: 85 and up is Ready, 70 to 84 Ready with conditions, 55 to 69 Needs revision, and below 55 Not ready. The verdict drops a level if risk or acceptance criteria score 1 or less, or two or more dimensions score 2 or less.</p></div>
    </div>
  </div>
</section>
<footer><div class="wrap" id="source"></div></footer>

`;
(window.READINESS_DATA ? Promise.resolve(window.READINESS_DATA) : fetch('data.json', {cache: 'no-store'}).then(r => r.json())).then(D => {
const M = D.meta || {};
document.title = M.title || 'Feature readiness';
document.getElementById('eyebrow').textContent = M.eyebrow || '';
const stamp = document.getElementById('stamp');
stamp.textContent = (M.pulled || '') + ' ';
if (/^https:\/\/[a-z0-9-]+\.aha\.io\//.test(M.report_url || '')) { const a = document.createElement('a'); a.href = M.report_url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Open the Aha! report'; stamp.appendChild(a); }
if (D.version) { const v = document.createElement('span'); v.className = 'ver'; v.textContent = 'aha-feature-readiness ' + D.version; stamp.appendChild(v); }
document.getElementById('source').textContent = M.source || '';

const F = D.features, PMS = Object.keys(D.pms);
const ENG = D.eng !== false;  /* false when the run left out the engineering review preview */
if (!ENG) {
  document.querySelector('#sort option[value=eng]').remove();
  document.getElementById('engrule').remove();
  document.getElementById('viewnote').textContent = 'Open a feature to see its to-do list.';
}
const DIMS = ['Scope & completeness','Risk','Testability','Coverage','Acceptance criteria','Release readiness','Regression & detection','Automation readiness'];
const W = [14,16,14,12,16,14,10,4];
const ORDER = {'Not ready':0,'Ready':1};
const STLAB = {'Ready':'Ready','Not ready':'Not ready'};
const stc = s => s === 'Ready' ? 'st-Ready' : 'st-Not';
const STRICT = D.strict_names !== false;  /* false when this report doesn't require a passing name for Ready */
if (!STRICT) {
  document.getElementById('readyrule').textContent = 'The right initiative under an open goal, a PRD that states the problem, a Value, and a product area. This report does not require a passing name for Ready.';
  document.getElementById('namerule').textContent = '10 points, all or nothing. This report does not require it for Ready.';
}
const col = n => n >= 80 ? 'var(--ready)' : n >= 60 ? 'var(--mid)' : 'var(--work)';
const bcol = n => n >= 80 ? '#5cc98a' : n >= 60 ? '#d79bdb' : '#ff5a4d';
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const plain = s => String(s).replace(/<[^>]+>/g, '');
const text = s => { const d = document.createElement('div'); d.innerHTML = s; return d.textContent; };  /* built HTML to plain text */
const avg = a => a.length ? Math.round(a.reduce((x, y) => x + y, 0) / a.length) : 0;

const ISSUES = [
  {k:'ini', l:'Right initiative', test:() => true, pass:f => f.ini_s === 'pass'},
  {k:'goal', l:'Rolls up to an open goal', test:() => true, pass:f => f.goal_s === 'pass'},
  {k:'mf', l:'Master feature matches', test:() => true, pass:f => f.mf_s === 'pass'},
  {k:'val', l:'Value entered', test:() => true, pass:f => !!f.val},
  {k:'pa', l:'Product area selected', test:() => true, pass:f => f.pa},
  {k:'type', l:'Type matches the work', test:() => true, pass:f => !f.mistyped},
  ...['Problem','Persona','Evidence','Scope'].map(n => ({k:'c-'+n, l:'PRD '+n.toLowerCase()+(n==='Scope'?' and use cases':''),
     test:f => f.cats.some(c => c.n === n && c.v !== null), pass:f => f.cats.some(c => c.n === n && c.v === 2)})),
  {k:'name', l:'Name meets the standard', test:f => !!f.nm, pass:f => f.nm.s === 'pass'}
];
const nameBad = () => F.filter(f => f.nm && f.nm.s === 'fail').length;

let S = {q:'', pm:'all', state:'all', issue:'all', sort:'state'};
try { Object.assign(S, JSON.parse(localStorage.getItem('rr-filters') || '{}')); } catch (e) {}
if (!ENG && S.sort === 'eng') S.sort = 'state';
if (S.state !== 'all' && !(S.state in ORDER)) S.state = 'all';  /* a filter saved by an older page */
const open = new Set();
const save = () => { try { localStorage.setItem('rr-filters', JSON.stringify(S)); } catch (e) {} };

/* header */
const cnt = s => F.filter(f => f.state === s).length;
document.getElementById('headline').textContent = `${cnt('Ready')} of ${F.length} features are ready`;
document.getElementById('lede').textContent = `${cnt('Not ready')} need work. The average score is ${avg(F.map(f => f.score))} out of 100 across ${PMS.length} PMs. ${nameBad() === 1 ? '1 feature name needs' : nameBad() + ' feature names need'} fixing${STRICT ? '' : ', which this report does not require for Ready'}.`;

function renderKpis() {
  const k = [['Ready', cnt('Ready'), '#5cc98a'], ['Not ready', cnt('Not ready'), '#ff5a4d']];
  document.getElementById('kpis').innerHTML = k.map(([s, n, c]) =>
    `<button class="kpi" type="button" data-state="${s}" aria-pressed="${S.state === s}"><b style="color:${c}">${n}</b><span>${STLAB[s]}</span></button>`).join('') +
    `<button class="kpi" type="button" data-state="all" aria-pressed="false"><b style="color:${bcol(avg(F.map(f => f.score)))}">${avg(F.map(f => f.score))}</b><span>Average score</span></button>` +
    `<button class="kpi" type="button" data-issue="name" aria-pressed="${S.issue === 'name'}"><b style="color:${nameBad() ? '#ff5a4d' : '#5cc98a'}">${nameBad()}</b><span>Names to fix</span></button>`;
}
function renderPmChart() {
  /* Fewest ready first, then lowest average score, so the PMs who need the most help lead. */
  const share = p => { const r = F.filter(f => f.pm === p); return [r.filter(f => f.state === 'Ready').length / r.length, avg(r.map(f => f.score))]; };
  const order = PMS.slice().sort((a, b) => { const x = share(a), y = share(b); return x[0] - y[0] || x[1] - y[1] || a.localeCompare(b); });
  document.getElementById('pmrows').innerHTML = order.map(p => {
    const r = F.filter(f => f.pm === p), n = r.length;
    /* Not ready is left unfilled, so the empty track is what is missing. */
    const seg = ['Ready','Not ready'].map(s => {
      const c = r.filter(f => f.state === s).length;
      return c ? `<i style="width:${100 * c / n}%;background:${s === 'Ready' ? '#5cc98a' : 'transparent'}" title="${c} ${STLAB[s].toLowerCase()}"></i>` : '';
    }).join('');
    const a = avg(r.map(f => f.score));
    const rc = r.filter(f => f.state === 'Ready').length;
    return `<button class="pmrow" type="button" data-pm="${esc(p)}" aria-pressed="${S.pm === p}"><span class="nm">${esc(D.pms[p])}<small>${n} feature${n === 1 ? '' : 's'}</small></span><span class="rd"><span class="stack">${seg}</span><span class="cnt">${rc} of ${n}</span></span><span class="av" aria-label="average score ${a}">${a}</span></button>`;
  }).join('');
}
function renderSeg() {
  document.getElementById('pmseg').innerHTML = [['all', 'All PMs'], ...PMS.map(p => [p, p])].map(([v, l]) =>
    `<button type="button" data-pm="${esc(v)}" aria-pressed="${S.pm === v}">${esc(l)}</button>`).join('');
}
function renderIssueSelect() {
  document.getElementById('issue').innerHTML = `<option value="all">All checks</option>` +
    ISSUES.map(i => `<option value="${i.k}">Misses: ${esc(i.l)}</option>`).join('');
  document.getElementById('issue').value = S.issue;
  document.getElementById('sort').value = S.sort;
  document.getElementById('q').value = S.q;
}
function renderLost() {
  const base = F.filter(f => S.pm === 'all' || f.pm === S.pm);
  document.getElementById('lost').innerHTML = ISSUES.map(i => {
    const d = base.filter(i.test), n = d.filter(i.pass).length, fr = d.length ? n / d.length : 1;
    return `<button type="button" data-issue="${i.k}" aria-pressed="${S.issue === i.k}"><span>${esc(i.l)}</span><span class="n">${n} of ${d.length}</span><span class="meter"><i style="width:${Math.round(fr * 100)}%;background:${col(Math.round(fr * 100))}"></i></span></button>`;
  }).join('');
}

/* feature card */
const COPY_ICON = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>';
const CHECK_ICON = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg>';
function copyName(btn) {
  const value = btn.dataset.copy, note = btn.querySelector('.copied');
  const done = (ok, msg) => {
    btn.classList.toggle('ok', ok);
    btn.innerHTML = (ok ? CHECK_ICON : COPY_ICON) + '<span class="copied" aria-live="polite"></span>';
    btn.querySelector('.copied').textContent = msg;
    clearTimeout(btn._t);
    btn._t = setTimeout(() => { btn.classList.remove('ok'); btn.innerHTML = COPY_ICON + '<span class="copied" aria-live="polite"></span>'; }, 2000);
  };
  const fallback = () => {
    const el = btn.previousElementSibling, r = document.createRange();
    r.selectNodeContents(el); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
    let ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
    done(ok, ok ? 'Copied' : (/Mac|iPhone|iPad/.test(navigator.platform) ? 'Press ⌘C to copy' : 'Press Ctrl+C to copy'));
  };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(value).then(() => done(true, 'Copied'), fallback);
  else fallback();
  if (note) note.textContent = '';
}
const sym = s => s === 'pass' ? '<b class="ok">✓</b>' : s === 'fail' ? '<b class="no">✕</b>' : '<b class="na">–</b>';
function segs(d) {
  if (d === null || d === undefined) return '<span class="na" style="font-size:13px">n/a</span>';
  const c = d >= 3 ? 'var(--ready)' : d === 2 ? 'var(--mid)' : 'var(--work)';
  return `<span class="segs">${[0,1,2,3].map(k => `<i style="${k < d ? 'background:' + c : ''}"></i>`).join('')}<span style="color:${d >= 2 ? c : 'var(--ink)'}">${d}/4</span></span>`;
}
function card(f) {
  const isOpen = open.has(f.id);
  const chips = f.cats.map(c => {
    const [k, w] = c.v === null ? ['cn', 'n/a'] : [['c0','c1','c2'][c.v], ['missing','partial','complete'][c.v]];
    return `<span class="chip ${k}">${esc(c.n)}: ${w}</span>`;
  }).join('');
  const nm = f.nm || {s:'pass', issues:[], new:'', mismatch:''};
  const nameTip = nm.s === 'fail' ? `<span class="tip"><button type="button" class="tipbtn" aria-label="Why rename ${esc(f.id)}" aria-describedby="tip-${esc(f.id)}">i</button><span class="tipbox" role="tooltip" id="tip-${esc(f.id)}"><b>Current name</b>${esc(f.name)}${nm.issues.map(([r, l, t]) => `<b>Rule ${r} · ${esc(l)}</b>${esc(text(t))}`).join('')}<small>${STRICT ? 'Worth 10 points, and needed for Ready.' : 'Worth 10 points. Not required for Ready in this report.'}</small></span></span>` : '';
  const todos = f.todos.length
    ? `<ol class="todo">${f.todos.map(([l, t]) => `<li><span><em>${esc(l)}</em>${t}</span></li>`).join('')}</ol>`
    : `<div class="done">✓ Nothing to do</div>`;
  const newLine = nm.s === 'fail' ? `<span class="fnew" style="display:block">Rename to: ${esc(nm.new)}</span>` : '';
  const e = f.eng;
  let engPanel = '';
  if (e) {
    const vcls = {'Ready':'c2','Ready with conditions':'c1','Needs revision':'c1','Not ready':'c0'}[e.verdict];
    const dims = DIMS.map((n, i) => `<div class="dim"><span>${n} <span class="w">${W[i]}%</span></span>${segs(e.d[i])}</div>`).join('');
    const gaps = e.gaps.map(([i, t]) => `<li><b>${DIMS[i]}</b>${t}</li>`).join('');
    engPanel = `<div class="eng">
      <h3>Engineering review preview</h3>
      <p class="note">Doesn't change the score.</p>
      <div class="engtop">
        <div>Technical review readiness<b style="color:${col(e.trr)}">${e.trr}<small> / 100</small></b><span class="chip ${vcls}">${esc(e.verdict)}</span></div>
        <div>Intake basics present<b>${e.intake_n}<small> / 9</small></b></div>
      </div>
      <div style="font-size:14px;color:var(--sub)">Missing basics: ${esc(e.missing)}.</div>
      <div class="dims">${dims}</div>
      ${gaps ? `<h3 style="margin-top:12px">Biggest gaps</h3><ul class="gaps">${gaps}</ul>` : ''}
    </div>`;
  }
  return `<article class="feat${isOpen ? ' open' : ''}" id="${esc(f.id)}">
  <button class="fh" type="button" aria-expanded="${isOpen}" data-id="${esc(f.id)}">
    <span><span class="fid">${esc(f.id)}<span class="chev" aria-hidden="true">›</span></span>
      <span class="fname" style="display:block">${esc(f.name)}</span>${newLine}
      <span class="fmeta" style="display:block">${esc(D.pms[f.pm])} · ${esc(f.status)} · ${esc(f.kind)} · ${esc(f.area)}</span></span>
    <span class="fright"><span class="score" style="color:${col(f.score)}">${f.score}</span><span class="pill ${stc(f.state)}">${STLAB[f.state]}</span></span>
    <span class="checks"><span>PRD <b style="color:var(--ink)">${f.prd}/${f.prd_avail}</b></span><span>${sym(f.ini_s)}Initiative</span><span>${sym(f.goal_s)}Open goal</span><span>${sym(f.val ? 'pass' : 'fail')}Value${f.val ? ' ' + esc(f.val) : ''}</span><span>${sym(nm.s)}Name</span><span>${sym(f.pa ? 'pass' : 'fail')}Product area</span><span>${sym(f.mf_s)}Master feature</span></span>
  </button>
  <div class="fb"${e ? '' : ' style="grid-template-columns:minmax(0,1fr)"'}>
    <div>
      <h3>Initiative</h3><p style="margin:0 0 14px;font-size:15px">${f.ini}</p><h3>Goal</h3><p style="margin:0 0 14px;font-size:15px">${f.goal}</p>
      <h3>PRD by category</h3><div class="chips">${chips}</div>
      <h3>To do</h3>${todos}
      <h3 style="margin-top:16px">Name${nameTip}</h3>${nm.s === 'fail'
        ? `<p class="namefix">Rename to: <b class="newname">${esc(nm.new)}</b><button type="button" class="copybtn" data-copy="${esc(nm.new)}" aria-label="Copy the new name">${COPY_ICON}<span class="copied" aria-live="polite"></span></button></p>`
        : '<div class="done">✓ Meets the naming standard</div>'}
      <p style="margin:14px 0 0;font-size:14px"><a href="https://bmc.aha.io/features/${encodeURIComponent(f.id)}" target="_blank" rel="noopener">Open feature ${esc(f.id)} in Aha!</a></p>
    </div>
    ${engPanel}
  </div>
</article>`;
}

/* filtering and board */
function list() {
  const q = S.q.trim().toLowerCase();
  const iss = ISSUES.find(i => i.k === S.issue);
  let r = F.filter(f => (S.pm === 'all' || f.pm === S.pm) && (S.state === 'all' || f.state === S.state)
    && (!iss || (iss.test(f) && !iss.pass(f)))
    && (!q || (f.id + ' ' + f.name + ' ' + (f.nm ? f.nm.new : '') + ' ' + plain(f.ini) + ' ' + plain(f.goal) + ' ' + f.area + ' ' + f.kind + ' ' + D.pms[f.pm]).toLowerCase().includes(q)));
  const by = {state:(a, b) => ORDER[a.state] - ORDER[b.state] || a.score - b.score, low:(a, b) => a.score - b.score,
    high:(a, b) => b.score - a.score, eng:(a, b) => a.eng.trr - b.eng.trr, id:(a, b) => +a.id.split('-')[1] - +b.id.split('-')[1]}[S.sort];
  return r.sort((a, b) => by(a, b) || a.id.localeCompare(b.id));
}
function renderBoard() {
  const r = list();
  const any = S.q || S.pm !== 'all' || S.state !== 'all' || S.issue !== 'all';
  document.getElementById('count').textContent = `${r.length} of ${F.length} features`;
  document.getElementById('reset').hidden = !any;
  const board = document.getElementById('board');
  if (!r.length) { board.innerHTML = `<div class="empty">No features match these filters. <button class="reset" type="button" data-clear>Clear filters</button></div>`; return; }
  const groups = S.pm === 'all' ? PMS : [S.pm];
  board.innerHTML = groups.map(p => {
    const g = r.filter(f => f.pm === p);
    if (!g.length) return '';
    const all = F.filter(f => f.pm === p);
    const parts = ['Ready','Not ready'].map(s => [s, all.filter(f => f.state === s).length]).filter(x => x[1]).map(([s, n]) => `${n} ${s.toLowerCase()}`);
    return `<section class="group" id="pm-${esc(p)}"><div class="ghead"><h2>${esc(D.pms[p])}</h2><span>${g.length === all.length ? '' : g.length + ' shown · '}${all.length} features · ${parts.join(' · ')} · average ${avg(all.map(f => f.score))}</span></div>${g.map(card).join('')}</section>`;
  }).join('');
}
function renderAll() { renderKpis(); renderPmChart(); renderSeg(); renderLost(); renderBoard(); save(); }

/* events */
const setPm = p => { S.pm = S.pm === p && p !== 'all' ? 'all' : p; renderAll(); };
document.getElementById('pmrows').addEventListener('click', e => { const b = e.target.closest('[data-pm]'); if (b) { setPm(b.dataset.pm); document.getElementById('board').scrollIntoView({behavior:'smooth'}); } });
document.getElementById('pmseg').addEventListener('click', e => { const b = e.target.closest('[data-pm]'); if (b) { S.pm = b.dataset.pm; renderAll(); } });
document.getElementById('kpis').addEventListener('click', e => { const n = e.target.closest('[data-issue]'); if (n) { S.issue = S.issue === 'name' ? 'all' : 'name'; document.getElementById('issue').value = S.issue; renderAll(); document.getElementById('board').scrollIntoView({behavior:'smooth'}); return; } const b = e.target.closest('[data-state]'); if (b) { const s = b.dataset.state; S.state = S.state === s ? 'all' : s; renderAll(); document.getElementById('board').scrollIntoView({behavior:'smooth'}); } });
document.getElementById('lost').addEventListener('click', e => { const b = e.target.closest('[data-issue]'); if (b) { S.issue = S.issue === b.dataset.issue ? 'all' : b.dataset.issue; document.getElementById('issue').value = S.issue; renderAll(); } });
document.getElementById('issue').addEventListener('change', e => { S.issue = e.target.value; renderAll(); });
document.getElementById('sort').addEventListener('change', e => { S.sort = e.target.value; renderAll(); });
let qt; document.getElementById('q').addEventListener('input', e => { clearTimeout(qt); qt = setTimeout(() => { S.q = e.target.value; renderLost(); renderBoard(); save(); }, 120); });
const clear = () => { S = {q:'', pm:'all', state:'all', issue:'all', sort:S.sort}; renderIssueSelect(); renderAll(); };
document.getElementById('reset').addEventListener('click', clear);
document.getElementById('board').addEventListener('click', e => {
  if (e.target.closest('[data-clear]')) return clear();
  const cp = e.target.closest('.copybtn'); if (cp) return copyName(cp);
  if (e.target.closest('a')) return;
  const b = e.target.closest('.fh'); if (!b) return;
  const id = b.dataset.id, art = b.parentElement, isOpen = !open.has(id);
  isOpen ? open.add(id) : open.delete(id);
  art.classList.toggle('open', isOpen); b.setAttribute('aria-expanded', isOpen);
  if (isOpen) { try { history.replaceState(null, '', '#' + id); } catch (er) {} }
});
document.getElementById('openall').addEventListener('click', () => { list().forEach(f => open.add(f.id)); renderBoard(); });
document.getElementById('closeall').addEventListener('click', () => { open.clear(); renderBoard(); });
document.getElementById('railtoggle').addEventListener('click', e => { const r = document.getElementById('rail'); const on = r.classList.toggle('show'); e.target.setAttribute('aria-expanded', on); });
document.addEventListener('keydown', e => { if (e.key === '/' && document.activeElement.tagName !== 'INPUT') { e.preventDefault(); document.getElementById('q').focus(); } });

function fromHash() {
  const h = decodeURIComponent(location.hash.slice(1));
  const f = F.find(x => x.id === h);
  if (!f) return;
  S = {q:'', pm:'all', state:'all', issue:'all', sort:S.sort};
  open.add(f.id); renderIssueSelect(); renderAll();
  const el = document.getElementById(f.id); if (el) el.scrollIntoView({block:'start'});
}
window.addEventListener('hashchange', fromHash);
renderIssueSelect(); renderAll(); fromHash();

}).catch(() => { document.getElementById('board').innerHTML = '<div class="empty">The data for this page did not load.</div>'; });
})();
