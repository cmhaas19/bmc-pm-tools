/* Feature readiness renderer. Reads data.json (schema in the skill) and draws the page. */
(function () {
document.getElementById('app').innerHTML = `
<div class="topnav"><div class="wrap">
  <div class="brand"><img src="data:image/svg+xml;base64,PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0iVVRGLTgiPz4KPHN2ZyBpZD0iTGF5ZXJfMiIgZGF0YS1uYW1lPSJMYXllciAyIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMzgxLjYgNTc4LjEzIj4KICA8ZGVmcz4KICAgIDxzdHlsZT4KICAgICAgLmNscy0xIHsKICAgICAgICBmaWxsOiAjZmZmOwogICAgICB9CgogICAgICAuY2xzLTEsIC5jbHMtMiB7CiAgICAgICAgc3Ryb2tlLXdpZHRoOiAwcHg7CiAgICAgIH0KCiAgICAgIC5jbHMtMiB7CiAgICAgICAgZmlsbDogI2ZmNWE0ZDsKICAgICAgfQogICAgPC9zdHlsZT4KICA8L2RlZnM+CiAgPHBhdGggY2xhc3M9ImNscy0yIiBkPSJNNTYuNzksNjIuMTZ2NzMuNzVjMCwxMi40MywxMC40OCwzMC44MywyMS4xMiwzNy4xOWwxNDAuOCw4My40LDgyLjU0LTQ4LjkyTDU2Ljc5LDYyLjE2Wk0yMTguNzEsMzIyLjE5bC0xNDAuOTcsODMuNTdjLTEwLjY5LDYuMzYtMjEuMTgsMjQuNzQtMjEuMTgsMzcuMjF2NzMuMDZsMjQ0LjUzLTE0NC45Ny04Mi4zOC00OC44N2gwWk00Ny41Miw1NzguMTNjLTIzLjYsMC00Ny41Mi0xOC4yNS00Ny41Mi01My4ydi04MS45NWMwLTMyLjQ0LDIxLjA2LTY5LjI5LDQ4Ljk1LTg1Ljg0bDExNC4yOC02Ny43OC0xMTQuMTUtNjcuNjNDMjEuMjMsMjA1LjIuMjUsMTY4LjMyLjI1LDEzNS45MVY1My4xOUMuMjUsMTguMjUsMjQuMDcsMCw0Ny42NSwwYzEwLjEzLDAsMjAuMywyLjk5LDMwLjI2LDguOThsMjU4LjE1LDE1My41MmMxNy45OCwxMC42NywyOC4yNiwyNy4xNywyOC4yNiw0NS4wOHMtMTAuMzMsMzQuNDgtMjguMyw0NS4xNmwtNjEuODgsMzYuNjEsNjEuODIsMzYuNTljMTguMDMsMTAuNzEsMjguMzYsMjcuMTUsMjguMzYsNDUuMTJzLTEwLjMzLDM0LjQ1LTI4LjM2LDQ1LjA5bC0yNTguMjIsMTUzLjA2Yy05Ljk4LDUuOTUtMjAuMTIsOC45Mi0zMC4yMyw4LjkyIi8+CiAgPHBhdGggY2xhc3M9ImNscy0xIiBkPSJNNTU1LjE1LDM4NC45NWM3Ljg2LDE3LjQ2LDI2LjU1LDI5LjMzLDQ3LjM4LDI5LjMzLDM3Ljc4LDAsNjAuMzItMzAuNDcsNjAuMzItNzAuNDhzLTIyLjU1LTcxLjA1LTYwLjMyLTcxLjA1Yy0yMC4yOCwwLTM5LjUyLDEyLjQzLTQ3LjM4LDI5LjMzdjgyLjg4aDBaTTU1NS4xNSw0NjkuNTJoLTcwLjQ4VjEwMy4wMWg3MC40OHYxMzUuMzRjMTEuMy0xMy41MiwzNi4xMi0yNi41Niw2My4xNi0yNi41Niw3My4yOSwwLDExNC40Myw1OS44MiwxMTQuNDMsMTMyLjAxcy00MS4xNCwxMzEuMzYtMTE0LjQzLDEzMS4zNmMtMjcuMDQsMC01MS44Ni0xMi45OS02My4xNi0yNi40N3YyMC44NGgwWiIvPgogIDxwYXRoIGNsYXNzPSJjbHMtMSIgZD0iTTEwMzkuMiwyMTEuNzljNTEuODgsMCw4Mi44OSwzNi4xMiw4Mi44OSw5My4wNXYxNjQuNjloLTY5Ljk0di0xNDkuOThjMC0yNy4xLTExLjg0LTQ1LjEtMzYuMDctNDUuMS0xOC4wMywwLTM0LjQsMTEuMjQtMzguOTUsMzIuNjl2MTYyLjM5aC03MC40NXYtMTQ5Ljk4YzAtMjcuMS0xMS4yMS00NS4xLTM1LjQ3LTQ1LjEtMTguMDUsMC0zNC45OCwxMS4yNC0zOS41NiwzMi42OXYxNjIuMzloLTY5Ljg1di0yNTIuMDRoNjkuODV2MjAuODVjMTIuNDctMTUuNzUsMzUuNi0yNi41NSw2My44MS0yNi41NSwyOS44MiwwLDUzLjU3LDEzLjU5LDY3LjYsMzIuMTQsMTYuMzMtMTguMDMsNDAuNjItMzIuMTQsNzYuMTQtMzIuMTQiLz4KICA8cGF0aCBjbGFzcz0iY2xzLTEiIGQ9Ik0xMjcxLjA4LDIxMS43OWM2My4yMywwLDEwMy4yMywzNy4yNCwxMTAuNTIsOTAuNzloLTY4LjczYy00LTE5LjEzLTE5LjE1LTMwLjk4LTQxLjc5LTMwLjk4LTMyLjA0LDAtNTEuNzgsMjkuMzMtNTEuNzgsNzIuMnMxOS43NCw3MS42Miw1MS43OCw3MS42MmMyMi42NCwwLDM3Ljc5LTExLjksNDEuNzktMzAuOTdoNjguNzNjLTcuMjksNTQuMDQtNDcuMjksOTAuNzEtMTEwLjUyLDkwLjcxLTcxLjU1LDAtMTIxLjI0LTUzLjYyLTEyMS4yNC0xMzEuMzdzNDkuNjktMTMyLjAxLDEyMS4yNC0xMzIuMDEiLz4KPC9zdmc+" alt="BMC"><span id="eyebrow"></span></div>
  <div class="tablist" id="tablist" role="tablist" aria-label="Report views" hidden>
    <button class="tab" role="tab" id="tab-features" aria-selected="true" aria-controls="fview" data-tab="features">Features</button>
    <button class="tab" role="tab" id="tab-goals" aria-selected="false" aria-controls="gview" tabindex="-1" data-tab="goals">Goals and initiatives</button>
  </div>
</div></div>
<div id="fview" role="tabpanel" aria-labelledby="tab-features">
<header class="band">
  <div class="wrap grid">
    <div>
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
      <div id="valtile"><b>15</b><strong>Value and size</strong><span>7.5 for a Value from 1 to 5, and 7.5 for an Engineering size</span></div>
      <div id="nametile"><b>10</b><strong>Name</strong><span>Meets the naming standard</span></div>
      <div><b>8</b><strong>Product area</strong><span>Selected on the feature</span></div>
      <div><b>7</b><strong>Master feature</strong><span>Links to no other initiative or goal</span></div>
    </div>
    <div class="rules">
      <div><strong>Ready</strong><p id="readyrule">The right initiative under an open goal, a PRD that states the problem, a Value, a product area, an Engineering size, and a name that meets the standard.</p></div>
      <div><strong>PRD</strong><p>Each category is 10 if complete, 5 if partial, and 0 if missing. Evidence means named accounts, cases, blocked deals, or a competitive gap. Business value, metrics, and an out-of-scope list are not scored this round.</p></div>
      <div><strong>Internal</strong><p>Same checks, but the PRD counts problem and scope only. Customer-facing items typed Internal are flagged to change to Feature and scored as Features.</p></div>
      <div><strong>Feature name</strong><p><span id="namerule">10 points, all or nothing, and needed for Ready.</span> A name says what the user can do once the feature ships, in 2 to 6 words and at most 10, with no prefix that repeats a field, one capability, and no filler, status, or notes. A failing name gets a recommended name.</p></div>
      <div><strong>Engineering size</strong><p><span id="sizerule">7.5 points, split from Value's 15, and needed for Ready.</span> Any value in the Engineering size field counts. A feature with no size gets a to-do to ask engineering for one.</p></div>
      <div><strong>Value check</strong><p>Not scored, and never changes Ready. Each feature under an open goal is rated against that goal's metric: 5 directly moves the goal metric and is required to reach it, backed by named accounts or ACV. Examples are a logged deal or migration blocker, or a residency or certification requirement on a named pursuit. 4 is a large contribution to the metric, backed by a specific source such as named accounts, a VoC finding, a cluster of support tickets, or Pendo usage data. 3 is a real contribution to the goal, but the evidence is indirect or the impact on the metric is not traceable. 2 is enabling or adjacent work that helps the goal through something else. 1 is a marginal effect on the goal metric. A Value that differs from this rating gets a ⚠ and a to-do.</p></div>
      <div id="engrule"><strong>Engineering review preview</strong><p>Uses the engineering team's PRD quality guide and doesn't change the score. Intake counts 9 basics: problem, customer value, persona, success metrics, scope, numbered requirements, acceptance criteria, dependencies, and risks. Technical review readiness scores 8 weighted dimensions from 0 (missing) to 4 (strong) into a score out of 100: 85 and up is Ready, 70 to 84 Ready with conditions, 55 to 69 Needs revision, and below 55 Not ready. The verdict drops a level if risk or acceptance criteria score 1 or less, or two or more dimensions score 2 or less.</p></div>
    </div>
  </div>
</section>
</div>

<div id="gview" role="tabpanel" aria-labelledby="tab-goals" hidden>
<header class="band">
  <div class="wrap grid">
    <div>
      <h1>Goals and initiatives</h1>
      <p class="lede" id="glede"></p>
      <div class="kpis" id="gkpis"></div>
      <div class="stamp" id="gstamp"></div>
    </div>
    <div class="pmchart">
      <h2>Readiness by team</h2>
      <p>Goals and initiatives that pass every check. Select a team to filter the board.</p>
      <div class="pmrow pmhead" aria-hidden="true"><span>Team</span><span class="rd">Ready</span><span class="av">Avg score</span></div>
      <div id="gteams"></div>
      <div class="legend"><span><i style="background:#5cc98a"></i>Ready</span><span><i class="sw-empty"></i>Not ready</span></div>
    </div>
  </div>
</header>
<nav class="bar gbar" aria-label="Goal filters">
  <div class="wrap">
    <div class="seg" id="gshow" role="group" aria-label="Show">
      <button type="button" data-show="both">Both</button><button type="button" data-show="goals">Goals</button><button type="button" data-show="inis">Initiatives</button>
    </div>
    <label class="search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="gq" type="search" placeholder="Search names, IDs, people" aria-label="Search goals and initiatives"></label>
    <select id="grep" aria-label="In the report"><option value="all">Report: all</option><option value="in">In the report</option><option value="out">Not in the report</option></select>
    <select id="gteam" aria-label="Team"></select>
    <select id="gsort" aria-label="Sort"><option value="state">Sort: needs work first</option><option value="low">Sort: lowest score</option><option value="old">Sort: oldest first</option><option value="new">Sort: newest first</option><option value="feats">Sort: most features</option><option value="id">Sort: ID</option></select>
    <span class="count" id="gcount"></span>
    <button class="reset" id="greset" type="button">Clear filters</button>
    <button class="reset railtoggle" id="grailtoggle" type="button" aria-expanded="false">Where points are lost</button>
  </div>
</nav>
<div class="wrap main">
  <aside class="rail" id="grail">
    <div class="box">
      <h2>Where points are lost</h2>
      <p>Share passing each check. Select one to see what misses it.</p>
      <div class="lost" id="glost"></div>
    </div>
    <div class="box">
      <h2>View</h2>
      <p>Open a goal or initiative to see its to-do list.</p>
      <div class="tools"><button type="button" id="gopenall">Open all</button><button type="button" id="gcloseall">Close all</button><a href="#ghow" style="align-self:center;font-size:14px">How checks work</a></div>
    </div>
  </aside>
  <main id="gboard" aria-live="polite"></main>
</div>
<section class="how" id="ghow">
  <div class="wrap">
    <h2>How goal and initiative checks work</h2>
    <p>Every open goal on the report's workspace line is checked, with its initiatives, whether or not the report touches it. Goals and initiatives each earn up to 100 points, and Ready means every scored check passes. Recommendations and the no-linked-features warning never count toward the score or Ready. A goal is closed when its time frame is Deprecated or has ended, its progress is 100, or its status is Abandoned or Achieved. Closed goals are left out, and initiatives under them that hold report features are listed under Report features outside open goals.</p>
    <p>Only what standard Aha! fields support is checked, so goal owners, scope sections, and time frames are not checked.</p>
    <h3>Goals</h3>
    <div class="weights gweights">
      <div><b>40</b><strong>Metric</strong><span>One measure, a target, a baseline or plan, a period, and an outcome rather than a count of work done, at 8 each</span></div>
      <div><b>25</b><strong>Required fields</strong><span>Description, success metric, and success metric status</span></div>
      <div><b>20</b><strong>Structure</strong><span>Has open initiatives, and no features linked straight to the goal</span></div>
      <div><b>15</b><strong>Name</strong><span>Team prefix, outcome first, sentence case, and 10 words or fewer</span></div>
    </div>
    <h3>Initiatives</h3>
    <div class="weights gweights i3">
      <div><b>40</b><strong>Required fields</strong><span>An owner in Assigned to, a description, and a workflow status</span></div>
      <div><b>40</b><strong>Structure</strong><span>Exactly one goal, the goal is open, and the initiative is active</span></div>
      <div><b>20</b><strong>Name</strong><span>Outcome first, sentence case, 10 words or fewer, and one idea. A team prefix is optional but must match the goal's team</span></div>
    </div>
    <div class="rules">
      <div><strong>Metric</strong><p>A growth ACV goal can anchor on the fiscal year plan instead of a baseline, and a count such as accounts or migrations can sit beside the lead metric as supporting detail. A metric that counts work the team delivers, such as blockers resolved or features started, fails the outcome check.</p></div>
      <div><strong>Recommended, not scored</strong><p>Initiatives are asked for an Outcome line and a "How we know it worked" line in the description. An initiative with no linked features in any release, created more than 45 days before the pull, gets a No linked features warning. None of these count toward the score or Ready.</p></div>
      <div><strong>Teams</strong><p>Goals are grouped by their name prefix: SaaS, Self-Hosted, Product experience (PX:), Jett (AI), and No team prefix. An initiative belongs to its goal's team.</p></div>
      <div><strong>Features</strong><p>Each initiative shows how many features link to it in Aha!, counting every release, and how many of those are in this report.</p></div>
      <div><strong>Created</strong><p>Initiatives show who created them and when. Aha! gives a created date for goals but not who created them.</p></div>
      <div><strong>In the report</strong><p>A goal or initiative is in the report when at least one feature in the report rolls up to it. Goals outside the report are still checked.</p></div>
      <div><strong>Read-only</strong><p>Nothing here changes Aha!. Recommended names and to-dos are text for the owner to act on.</p></div>
    </div>
  </div>
</section>
</div>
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
const STRICT_SIZE = D.strict_size !== false;  /* false when this report doesn't require an Engineering size for Ready */
if (!STRICT || !STRICT_SIZE) {
  const need = ['The right initiative under an open goal', 'a PRD that states the problem', 'a Value', 'a product area'];
  if (STRICT_SIZE) need.push('an Engineering size');
  if (STRICT) need.push('a name that meets the standard');
  const skip = [!STRICT && 'a passing name', !STRICT_SIZE && 'an Engineering size'].filter(Boolean).join(' or ');
  document.getElementById('readyrule').textContent = `${need.slice(0, -1).join(', ')}, and ${need[need.length - 1]}. This report does not require ${skip} for Ready.`;
}
if (!STRICT) {
  document.getElementById('namerule').textContent = 'Earns no points, and this report does not require it for Ready.';
  document.getElementById('nametile').innerHTML = '<b>0</b><strong>Name</strong><span>Not scored in this report</span>';
}
if (!STRICT_SIZE) {
  document.getElementById('sizerule').textContent = 'Earns no points, and this report does not require it for Ready.';
  document.getElementById('valtile').innerHTML = '<b>15</b><strong>Value</strong><span>1 to 5, feeds the 2x2</span>';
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
  {k:'valm', l:'Value matches the matrix', test:f => !!f.val_s, pass:f => f.val_s === 'pass'},
  {k:'pa', l:'Product area selected', test:() => true, pass:f => f.pa},
  {k:'size', l:'Engineering size entered', test:f => !f.size_na, pass:f => !!f.size},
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
document.getElementById('lede').textContent = `${cnt('Not ready')} need work. The average score is ${avg(F.map(f => f.score))} out of 100 across ${PMS.length} PMs. ${nameBad() === 1 ? '1 feature name needs' : nameBad() + ' feature names need'} fixing${STRICT ? '' : ', which does not change the score or Ready in this report'}.`;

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
  const nameTip = nm.s === 'fail' ? `<span class="tip"><button type="button" class="tipbtn" aria-label="Why rename ${esc(f.id)}" aria-describedby="tip-${esc(f.id)}">i</button><span class="tipbox" role="tooltip" id="tip-${esc(f.id)}"><b>Current name</b>${esc(f.name)}${nm.issues.map(([r, l, t]) => `<b>Rule ${r} · ${esc(l)}</b>${esc(text(t))}`).join('')}<small>${STRICT ? 'Worth 10 points, and needed for Ready.' : 'Names are optional in this report. This does not change the score or Ready.'}</small></span></span>` : '';
  const todos = f.todos.length
    ? `<ol class="todo">${f.todos.map(([l, t]) => `<li><span><em>${esc(l)}</em>${t}</span></li>`).join('')}</ol>`
    : `<div class="done">✓ Nothing to do</div>`;
  /* An optional name that fails is a warning, not a miss: it changes neither the score nor Ready. */
  const nameSym = nm.s === 'fail' && !STRICT ? '<b class="part" role="img" title="Fails the naming standard. Names are optional in this report." aria-label="Warning: fails the naming standard">⚠</b>' : sym(nm.s);
  const newLine = nm.s === 'fail' ? `<span class="fnew" style="display:block">Rename to: ${esc(nm.new)}</span>` : '';
  const valBlock = !f.val_calc ? '' : `<h3 style="margin-top:16px">Value check</h3>` + (f.val_s === 'pass'
    ? `<div class="done">✓ Value ${esc(f.val)} matches the matrix</div>`
    : `<p style="margin:0;font-size:15px">${f.val_s === 'warn' ? `<b class="part" aria-hidden="true">⚠</b> Entered ${esc(f.val)} · ` : 'None entered · '}the matrix supports <b>${f.val_calc}</b>. ${f.val_note}</p>`);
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
    <span class="checks"><span>PRD <b style="color:var(--ink)">${f.prd}/${f.prd_avail}</b></span><span>${sym(f.ini_s)}Initiative</span><span>${sym(f.goal_s)}Open goal</span><span>${sym(f.val ? 'pass' : 'fail')}Value${f.val ? ' ' + esc(f.val) : ''}${f.val_s === 'warn' ? ` <b class="part" role="img" title="The matrix supports ${f.val_calc}" aria-label="Warning: the matrix supports ${f.val_calc}">⚠</b>` : ''}</span>${f.size_na ? '' : `<span>${sym(f.size ? 'pass' : 'fail')}Size${f.size ? ' ' + esc(f.size) : ''}</span>`}<span>${nameSym}Name</span><span>${sym(f.pa ? 'pass' : 'fail')}Product area</span><span>${sym(f.mf_s)}Master feature</span></span>
  </button>
  <div class="fb"${e ? '' : ' style="grid-template-columns:minmax(0,1fr)"'}>
    <div>
      <h3>Initiative</h3><p style="margin:0 0 14px;font-size:15px">${f.ini}</p><h3>Goal</h3><p style="margin:0 0 14px;font-size:15px">${f.goal}</p>
      <h3>PRD by category</h3><div class="chips">${chips}</div>
      <h3>To do</h3>${todos}
      ${valBlock}
      <h3 style="margin-top:16px">Name${nameTip}</h3>${nm.s === 'fail'
        ? `<p class="namefix">Rename to: <b class="newname">${esc(nm.new)}</b><button type="button" class="copybtn" data-copy="${esc(nm.new)}" aria-label="Copy the new name">${COPY_ICON}<span class="copied" aria-live="polite"></span></button></p>${STRICT ? '' : '<p style="margin:6px 0 0;font-size:14px;color:var(--faint)">Names are optional in this report. This does not change the score or Ready.</p>'}`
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

/* Keep the side panel and anchors below the pinned bars, which wrap to two lines on narrow screens. */
function pin() {
  const nav = document.querySelector('.topnav');
  document.querySelectorAll('#fview,#gview').forEach(v => {
    if (v.hidden) return;
    const bar = v.querySelector('.bar'), h = nav.offsetHeight + (getComputedStyle(bar).position === 'sticky' ? bar.offsetHeight : 0);
    v.querySelector('.rail').style.top = (h + 16) + 'px';
    document.documentElement.style.scrollPaddingTop = (h + 16) + 'px';
  });
}
addEventListener('resize', pin); pin();

/* Goals and initiatives tab. Built only when the run checked goals (D.gi). */
if (D.gi) goalsTab(D.gi);
function goalsTab(GI) {
const HOST = D.host || 'https://bmc.aha.io';
const PATH = {goal:'strategic_imperatives', ini:'initiatives', feat:'features'};
const alink = (id, kind) => `<a href="${HOST}/${PATH[kind]}/${encodeURIComponent(id)}" target="_blank" rel="noopener">${esc(id)}</a>`;
const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const day = d => { if (!d) return 'an unknown date'; const [y, m, dd] = d.split('-').map(Number); return `${MON[m - 1]} ${dd}, ${y}`; };
document.getElementById('gstamp').textContent = M.pulled || '';
const GOALS = GI.goals, INIS = GI.inis, OUT = GI.outside, TEAMS = GI.teams;
const IBY = Object.fromEntries(INIS.concat(OUT).map(i => [i.id, i]));
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const MARK = {pass:['ok','✓'], fail:['no','✕'], part:['part','~']};
const mark = s => `<b class="${MARK[s][0]}">${MARK[s][1]}</b>`;
const GCHK = [['name','Name meets the standard'],['desc','Description'],['metric','Success metric'],['mstatus','Metric status'],
  ['one','One measure'],['target','Metric has a target'],['base','Metric has a baseline or plan'],['period','Metric has a period'],
  ['outcome','Metric measures an outcome'],['inis','Has open initiatives'],['nofeat','No features on the goal']].map(([k, l]) => ({k:'g_' + k, c:k, l}));
const ICHK = [['name','Name meets the standard'],['owner','Owner assigned'],['desc','Description'],['status','Status']].map(([k, l]) => ({k:'i_' + k, c:k, l}));
/* Recommended, not scored: never part of Ready, the score, or the summary's most common gap */
const RCHK = [['outcome','Outcome line'],['measure','Success measure line'],['linked','Has linked features (after 45 days)']].map(([k, l]) => ({k:'r_' + k, c:k, l, rec:true}));
const chk = k => GCHK.concat(ICHK, RCHK).find(c => c.k === k);
const val = (x, c) => c.rec ? x.rc[c.c] : x.ch[c.c];
const iniChk = () => G.chk.startsWith('i_') || G.chk.startsWith('r_');
let G = {q:'', rep:'all', team:'all', chk:'all', sort:'state', show:'both'};
const gopen = new Set();

/* tabs */
const tabs = document.getElementById('tablist');
tabs.hidden = false;
document.getElementById('tab-features').insertAdjacentHTML('beforeend', `<span>${F.length}</span>`);
document.getElementById('tab-goals').insertAdjacentHTML('beforeend', `<span>${GOALS.length} · ${INIS.length}</span>`);
function setTab(t, top) {
  const g = t === 'goals';
  document.getElementById('fview').hidden = g;
  document.getElementById('gview').hidden = !g;
  tabs.querySelectorAll('[role=tab]').forEach(b => { const on = b.dataset.tab === t; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; });
  try { history.replaceState(null, '', g ? '#goals' : location.pathname + location.search); } catch (e) {}
  pin();
  if (top) window.scrollTo({top: 0});
}
tabs.addEventListener('click', e => { const b = e.target.closest('[data-tab]'); if (b) setTab(b.dataset.tab, true); });
tabs.addEventListener('keydown', e => {
  if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
  const b = tabs.querySelector('[aria-selected=false]'); setTab(b.dataset.tab, false); b.focus();
});

/* filters */
const qm = x => { if (!G.q) return true; const q = G.q.toLowerCase();
  return [x.id, x.name, x.owner, x.by, x.metric].concat((x.goals || []).map(g => g[1])).some(v => v && String(v).toLowerCase().includes(q)); };
const inRep = x => x.in_report !== undefined ? x.in_report : x.feats.length > 0;
function iniVisible(i) {
  if (G.team !== 'all' && i.team !== G.team) return false;
  if (G.rep === 'in' && !inRep(i)) return false;
  if (G.rep === 'out' && inRep(i)) return false;
  if (G.chk.startsWith('g_')) return false;
  if (iniChk() && val(i, chk(G.chk))) return false;
  return qm(i);
}
function goalVisible(g, kids) {
  if (G.team !== 'all' && g.team !== G.team) return false;
  if (G.rep === 'in' && !g.in_report) return false;
  if (G.rep === 'out' && g.in_report) return false;
  if (G.chk.startsWith('g_') && g.ch[chk(G.chk).c]) return false;
  if (iniChk()) return kids && g.inis.some(id => iniVisible(IBY[id]));
  return !G.q || qm(g) || (kids && g.inis.some(id => qm(IBY[id])));
}
const SORT = {
  state: (a, b) => (a.state === 'Ready') - (b.state === 'Ready') || a.score - b.score,
  low: (a, b) => a.score - b.score,
  old: (a, b) => (a.at || '').localeCompare(b.at || ''),
  new: (a, b) => (b.at || '').localeCompare(a.at || ''),
  feats: (a, b) => (b.total !== undefined ? b.total : b.feats) - (a.total !== undefined ? a.total : a.feats),
  id: (a, b) => a.id.localeCompare(b.id, undefined, {numeric:true}),
};
const sorted = (arr) => arr.slice().sort((a, b) => SORT[G.sort](a, b) || a.id.localeCompare(b.id, undefined, {numeric:true}));

/* header */
const outsideN = OUT.reduce((n, i) => n + i.feats.length, 0) + GI.no_initiative;
function renderHead() {
  const gr = GOALS.filter(g => g.state === 'Ready').length, ir = INIS.filter(i => i.state === 'Ready').length;
  const top = (arr, cs) => cs.map(c => [c, arr.filter(x => !x.ch[c.c]).length]).sort((a, b) => b[1] - a[1])[0];
  const gf = top(GOALS, GCHK), inf = top(INIS, ICHK);
  const gap = (t, n, w) => t && n ? `${t.l.toLowerCase()} (${plural(n, w)} miss it)` : 'none';
  document.getElementById('glede').textContent = `${gr} of ${plural(GOALS.length, 'open goal')} and ${ir} of ${plural(INIS.length, 'initiative')} pass every check. The most common goal gap is ${gap(gf && gf[0], gf ? gf[1] : 0, 'goal')}, and the most common initiative gap is ${gap(inf && inf[0], inf ? inf[1] : 0, 'initiative')}.`;
  document.getElementById('gkpis').innerHTML = [
    [`${gr}/${GOALS.length}`, 'Goals ready', 'goals', G.show === 'goals'],
    [`${ir}/${INIS.length}`, 'Initiatives ready', 'inis', G.show === 'inis'],
    [`${GOALS.filter(g => g.in_report).length}/${GOALS.length}`, 'Goals in the report', 'in', G.rep === 'in'],
    [`${outsideN}`, `Report features outside open goals, of ${GI.total_feats}`, 'outside', false],
  ].map(([b, s, k, on]) => `<button class="kpi" type="button" data-k="${k}" aria-pressed="${on}"><b>${b}</b><span>${esc(s)}</span></button>`).join('');
  document.getElementById('gteams').innerHTML = TEAMS.map(t => {
    const all = GOALS.filter(g => g.team === t).concat(INIS.filter(i => i.team === t));
    if (!all.length) return '';
    const gs = GOALS.filter(g => g.team === t).length, r = all.filter(x => x.state === 'Ready').length, a = avg(all.map(x => x.score));
    return `<button type="button" class="pmrow" data-team="${esc(t)}" aria-pressed="${G.team === t}"><span class="nm">${esc(t)}<small>${plural(gs, 'goal')} · ${plural(all.length - gs, 'initiative')}</small></span><span class="rd"><span class="stack">${r ? `<i style="width:${100 * r / all.length}%;background:#5cc98a"></i>` : ''}</span><span class="cnt">${r} of ${all.length}</span></span><span class="av" aria-label="average score ${a}">${a}</span></button>`;
  }).join('');
}

/* side panel: only the checks that fit the view */
function renderLost() {
  const gs = GOALS.filter(g => G.team === 'all' || g.team === G.team), is = INIS.filter(i => G.team === 'all' || i.team === G.team);
  const row = (c, arr) => { const n = arr.filter(x => val(x, c)).length, p = arr.length ? Math.round(n / arr.length * 100) : 100;
    return `<button type="button" data-chk="${c.k}" aria-pressed="${G.chk === c.k}"><span>${esc(c.l)}</span><span class="n">${n} of ${arr.length}</span><span class="meter"><i style="width:${p}%;background:${col(p)}"></i></span></button>`; };
  document.getElementById('glost').innerHTML = (G.show !== 'inis' ? `<h3>Goals</h3>${GCHK.map(c => row(c, gs)).join('')}` : '')
    + (G.show !== 'goals' ? `<h3>Initiatives</h3>${ICHK.map(c => row(c, is)).join('')}<h3 class="recdiv">Recommended, not scored</h3>${RCHK.map(c => row(c, is)).join('')}` : '');
}

/* cards */
function descBlock(rows) {
  if (!rows.length) return '';
  if (!rows.some(r => r[0])) return `<p class="gdesc">${rows[0][1]}</p>`;
  return `<dl class="dstack">${rows.map(([k, v]) => k ? `<dt>${esc(k)}</dt><dd>${v || '<span class="na">Empty</span>'}</dd>` : `<dd class="free">${v}</dd>`).join('')}</dl>`;
}
function nameTodo(x) {
  const nm = x.nm;
  if (!nm || nm.s === 'pass') return '';
  const tip = `<span class="tip"><button type="button" class="tipbtn" aria-label="Why rename ${esc(x.id)}" aria-describedby="gtip-${esc(x.id)}">i</button><span class="tipbox" role="tooltip" id="gtip-${esc(x.id)}"><b>Current name</b>${esc(x.name)}${nm.issues.map(([l, t]) => `<b>${esc(l)}</b>${esc(text(t))}`).join('')}</span></span>`;
  return `<li><span><em>Name</em>${tip} ${nm.new
    ? `Rename to <b class="newname">${esc(nm.new)}</b><button type="button" class="copybtn" data-copy="${esc(nm.new)}" aria-label="Copy the new name">${COPY_ICON}<span class="copied" aria-live="polite"></span></button>`
    : 'Rename to meet the naming standard. No recommended name yet.'}</span></li>`;
}
function todoBlock(x, empty) {
  const items = x.todos.map(([l, t]) => `<li><span><em>${esc(l)}</em>${t}</span></li>`).join('') + nameTodo(x);
  return items ? `<ol class="todo">${items}</ol>` : `<div class="done">✓ ${empty}</div>`;
}
const recBlock = x => x.recs && x.recs.length ? `<h3>Recommended</h3><p class="recnote">Not scored and never blocks Ready.</p><ul class="recs">${x.recs.map(([l, t]) => `<li><span><em>${esc(l)}</em>${t}</span></li>`).join('')}</ul>` : '';
const featBadge = i => `<span class="linked ${i.feats.length ? 'lk-in' : 'lk-out'}">${plural(i.total, 'feature')} · ${i.feats.length ? i.feats.length + ' in report' : 'none in report'}</span>`;
function iniCard(i, showGoal) {
  const id = 'gi-' + i.id, isOpen = gopen.has(id);
  const goals = i.goals.length ? i.goals.map(([g, n, o]) => `${alink(g, 'goal')} ${esc(n)}${o ? '' : ' <span class="no">(closed)</span>'}`).join('; ') : 'None';
  return `<article class="ini${isOpen ? ' open' : ''}" id="${esc(id)}">
    <button type="button" class="ih" data-open="${esc(id)}" aria-expanded="${isOpen}">
      <span><span class="fid">${alink(i.id, 'ini')}</span><span class="gtype">Initiative</span><span class="chev" aria-hidden="true">›</span>
        <span class="fname" style="display:block">${esc(i.name)}</span>
        ${showGoal ? `<span class="gmetric" style="display:block"><b>Goal:</b> ${goals}</span>` : ''}
        <span class="ginfo">${featBadge(i)}${i.warn ? `<span class="warnchip">No linked features · created ${day(i.at)}</span>` : ''}<span class="fmeta">${i.owner ? 'Owner: ' + esc(i.owner) : '<span class="no">No owner</span>'} · ${esc(i.status || 'No status')}</span></span>
        <span class="ginfo"><span class="fmeta">Created ${i.by ? 'by ' + esc(i.by) + ' on ' : ''}${day(i.at)}</span></span></span>
      <span class="fright"><span class="score" style="color:${col(i.score)}">${i.score}</span><span class="pill ${stc(i.state)}">${esc(i.state)}</span></span>
      <span class="checks"><span>${mark(i.sec.Name)}Name</span><span>${mark(i.sec.Fields)}Fields</span><span>${mark(i.sec.Structure)}Structure</span></span>
    </button>
    <div class="ib">
      ${descBlock(i.desc)}
      <h3>To do</h3>${todoBlock(i, 'Nothing to do')}
      ${recBlock(i)}
      ${i.feats.length ? `<h3>Report features</h3><p class="flinks">${i.feats.map(f => alink(f, 'feat')).join(' ')}</p>` : ''}
      <p style="margin:12px 0 0;font-size:14px"><a href="${HOST}/initiatives/${encodeURIComponent(i.id)}" target="_blank" rel="noopener">Open initiative ${esc(i.id)} in Aha!</a></p>
    </div>
  </article>`;
}
function goalCard(g, nested) {
  const id = 'g-' + g.id, isOpen = gopen.has(id), kids = g.inis.map(x => IBY[x]);
  const shown = nested ? sorted(kids.filter(iniVisible)) : [];
  const none = '<p class="no" style="font-size:15px;margin:0">No initiatives. Nothing can roll up to this goal.</p>';
  const list = !kids.length ? none : nested
    ? `<div class="inilist">${shown.map(i => iniCard(i, false)).join('') || '<p class="na">None match the filters.</p>'}</div>`
    : `<ul class="gaps">${kids.map(i => `<li>${alink(i.id, 'ini')} ${esc(i.name)} <span class="fmeta">· ${plural(i.total, 'feature')}, ${i.feats.length} in report · ${esc(i.state)}</span></li>`).join('')}</ul>`;
  const sub = [['one','One measure'],['target','Target'],['base','Baseline or plan'],['period','Period'],['outcome','Outcome, not output']].map(([k, l]) => `<span>${mark(g.ch[k] ? 'pass' : 'fail')}${l}</span>`).join('');
  return `<article class="feat${isOpen ? ' open' : ''}" id="${esc(id)}">
    <button type="button" class="fh" data-gopen="${esc(id)}" aria-expanded="${isOpen}">
      <span><span class="fid">${alink(g.id, 'goal')}</span><span class="gtype">Goal</span><span class="chev" aria-hidden="true">›</span>
        <span class="fname" style="display:block">${esc(g.name)}</span>
        <span class="gmetric" style="display:block"><b>Metric:</b> ${esc(g.metric || 'None')}</span>
        <span class="ginfo"><span class="linked ${g.in_report ? 'lk-in' : 'lk-out'}">${g.in_report ? `In report · ${plural(g.feats, 'feature')}` : 'Not in report'}</span><span class="fmeta">${plural(kids.length, 'initiative')}, ${kids.filter(i => i.state === 'Ready').length} ready</span></span>
        <span class="ginfo"><span class="fmeta">Created ${day(g.at)} · creator not available from Aha!</span></span></span>
      <span class="fright"><span class="score" style="color:${col(g.score)}">${g.score}</span><span class="pill ${stc(g.state)}">${esc(g.state)}</span></span>
      <span class="checks"><span>${mark(g.sec.Name)}Name</span><span>${mark(g.sec.Fields)}Fields</span><span>${mark(g.sec.Metric)}Metric</span><span>${mark(g.sec.Structure)}Structure</span></span>
    </button>
    <div class="fb">
      <div>${descBlock(g.desc)}
        <h3>To do</h3>${todoBlock(g, 'Nothing to do on the goal')}
        <h3 style="margin-top:16px">Metric</h3><div class="subchecks">${sub}</div>
        <p style="margin:12px 0 0;font-size:14px"><a href="${HOST}/strategic_imperatives/${encodeURIComponent(g.id)}" target="_blank" rel="noopener">Open goal ${esc(g.id)} in Aha!</a></p></div>
      <div><h3>Initiatives${nested && shown.length < kids.length ? ` (${shown.length} of ${kids.length} shown)` : ''}</h3>${list}</div>
    </div>
  </article>`;
}
function renderBoard() {
  const nested = G.show === 'both';
  let html = '', nG = 0, nI = 0;
  TEAMS.forEach(t => {
    if (G.team !== 'all' && G.team !== t) return;
    let head, body;
    if (G.show === 'inis') {
      const list = sorted(INIS.filter(i => i.team === t && iniVisible(i)));
      if (!list.length) return;
      nI += list.length;
      head = `${plural(list.length, 'initiative')}, ${list.filter(i => i.state === 'Ready').length} ready`;
      body = `<div class="inilist">${list.map(i => iniCard(i, true)).join('')}</div>`;
    } else {
      const list = sorted(GOALS.filter(g => g.team === t && goalVisible(g, nested)));
      if (!list.length) return;
      nG += list.length;
      if (nested) nI += list.reduce((n, g) => n + g.inis.filter(id => iniVisible(IBY[id])).length, 0);
      head = `${plural(list.length, 'goal')}, ${list.filter(g => g.state === 'Ready').length} ready`;
      body = list.map(g => goalCard(g, nested)).join('');
    }
    html += `<section class="group"><div class="ghead"><h2>${esc(t)}</h2><span>${head}</span></div>${body}</section>`;
  });
  if (G.show !== 'goals' && G.team === 'all' && G.rep !== 'out' && !G.chk.startsWith('g_')) {
    const orph = sorted(OUT.filter(i => qm(i) && (!iniChk() || !val(i, chk(G.chk)))));
    if (orph.length || (!G.q && G.chk === 'all')) {
      nI += orph.length;
      html += `<section class="group" id="outside"><div class="ghead"><h2>Report features outside open goals</h2><span>${plural(outsideN, 'feature')}</span></div>
        ${G.q || G.chk !== 'all' ? '' : `<div class="callout"><p><b>${GI.no_initiative} report feature${GI.no_initiative === 1 ? ' has' : 's have'} no initiative.</b> They roll up to nothing, so no goal above counts them.</p></div>`}
        <div class="inilist">${orph.map(i => iniCard(i, true)).join('')}</div></section>`;
    }
  }
  document.getElementById('gboard').innerHTML = html || '<div class="empty">Nothing matches these filters. <button class="reset" type="button" data-clear>Clear filters</button></div>';
  document.getElementById('gcount').textContent = G.show === 'inis' ? plural(nI, 'initiative') : G.show === 'goals' ? plural(nG, 'goal') : `${plural(nG, 'goal')} · ${plural(nI, 'initiative')}`;
}
function renderControls() {
  document.querySelectorAll('#gshow [data-show]').forEach(b => b.setAttribute('aria-pressed', b.dataset.show === G.show));
  document.getElementById('grep').value = G.rep;
  document.getElementById('gteam').value = G.team;
  document.getElementById('gsort').value = G.sort;
  document.getElementById('greset').hidden = !(G.q || G.rep !== 'all' || G.team !== 'all' || G.chk !== 'all');
}
function renderG() { renderHead(); renderLost(); renderControls(); renderBoard(); }

/* events */
document.getElementById('gteam').innerHTML = '<option value="all">All teams</option>' + TEAMS.map(t => `<option>${esc(t)}</option>`).join('');
const gclear = () => { G = {q:'', rep:'all', team:'all', chk:'all', sort:G.sort, show:G.show}; document.getElementById('gq').value = ''; renderG(); };
document.getElementById('greset').addEventListener('click', gclear);
document.getElementById('gshow').addEventListener('click', e => { const b = e.target.closest('[data-show]'); if (!b) return; G.show = b.dataset.show;
  if ((G.show === 'goals' && iniChk()) || (G.show === 'inis' && G.chk.startsWith('g_'))) G.chk = 'all'; renderG(); });
document.getElementById('grep').addEventListener('change', e => { G.rep = e.target.value; renderG(); });
document.getElementById('gteam').addEventListener('change', e => { G.team = e.target.value; renderG(); });
document.getElementById('gsort').addEventListener('change', e => { G.sort = e.target.value; renderBoard(); });
let gqt; document.getElementById('gq').addEventListener('input', e => { clearTimeout(gqt); gqt = setTimeout(() => { G.q = e.target.value.trim(); renderControls(); renderBoard(); }, 120); });
document.getElementById('gteams').addEventListener('click', e => { const b = e.target.closest('[data-team]'); if (!b) return; G.team = G.team === b.dataset.team ? 'all' : b.dataset.team; renderG(); document.getElementById('gboard').scrollIntoView({behavior:'smooth'}); });
document.getElementById('glost').addEventListener('click', e => {
  const b = e.target.closest('[data-chk]'); if (!b) return;
  G.chk = G.chk === b.dataset.chk ? 'all' : b.dataset.chk;
  if (iniChk() && G.show === 'both') GOALS.forEach(g => gopen.add('g-' + g.id));
  renderG();
});
document.getElementById('gkpis').addEventListener('click', e => {
  const b = e.target.closest('[data-k]'); if (!b) return;
  const k = b.dataset.k;
  if (k === 'outside') { G = {q:'', rep:'all', team:'all', chk:'all', sort:G.sort, show:G.show === 'goals' ? 'both' : G.show}; document.getElementById('gq').value = ''; renderG(); const o = document.getElementById('outside'); if (o) o.scrollIntoView({behavior:'smooth'}); return; }
  if (k === 'goals') G.show = G.show === 'goals' ? 'both' : 'goals';
  if (k === 'inis') G.show = G.show === 'inis' ? 'both' : 'inis';
  if (k === 'in') G.rep = G.rep === 'in' ? 'all' : 'in';
  if ((G.show === 'goals' && iniChk()) || (G.show === 'inis' && G.chk.startsWith('g_'))) G.chk = 'all';
  renderG(); document.getElementById('gboard').scrollIntoView({behavior:'smooth'});
});
document.getElementById('gopenall').addEventListener('click', () => { GOALS.forEach(g => gopen.add('g-' + g.id)); INIS.concat(OUT).forEach(i => gopen.add('gi-' + i.id)); renderBoard(); });
document.getElementById('grailtoggle').addEventListener('click', e => { const on = document.getElementById('grail').classList.toggle('show'); e.target.setAttribute('aria-expanded', on); });
document.getElementById('gcloseall').addEventListener('click', () => { gopen.clear(); renderBoard(); });
document.getElementById('gboard').addEventListener('click', e => {
  if (e.target.closest('[data-clear]')) return gclear();
  const cp = e.target.closest('.copybtn'); if (cp) return copyName(cp);
  if (e.target.closest('a') || e.target.closest('.tip')) return;
  const b = e.target.closest('[data-open],[data-gopen]'); if (!b) return;
  const id = b.dataset.open || b.dataset.gopen, o = !gopen.has(id);
  o ? gopen.add(id) : gopen.delete(id);
  b.parentElement.classList.toggle('open', o); b.setAttribute('aria-expanded', o);
});
renderG();
if (location.hash === '#goals') setTab('goals', false);
}

}).catch(() => { document.getElementById('board').innerHTML = '<div class="empty">The data for this page did not load.</div>'; });
})();
