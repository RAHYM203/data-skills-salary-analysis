/* All numbers come from data.js, written by src/skillpay/dashboard.py. */
(() => {
  const D = window.SKILLPAY, $ = id => document.getElementById(id);
  const label = Object.fromEntries(D.skills.map(s => [s.id, s.label]));
  const people = Object.fromEntries(D.countries.map(c => [c.name, c.n]));
  const ROLES = {all: 'data professionals', analyst: 'data analysts', scientist: 'data scientists', engineer: 'data engineers'};
  const ADS = {all: 'data-job', analyst: 'analyst', scientist: 'data scientist', engineer: 'data engineer'};
  const BASIC = 0.50, RARE = 0.10;      // basic: named in half of the ads; rare: in fewer than one in ten
  const LEFT = -0.17, RIGHT = 0.47;     // ends of the bar chart
  const known = new Set();
  let allChips = false, allRows = false;

  // Words and numbers
  const the = c => /^(United|Netherlands|Philippines|Czech R)/.test(c) ? 'the ' + c : c;
  const pct = v => { const n = Math.round(Math.abs(v) * 100); return (n === 0 ? '' : v > 0 ? '+' : '−') + n + '%'; };
  const range = (low, high) => `${pct(low)} to ${pct(high)}`;
  const share = v => v == null ? 'no data' : v < 0.01 ? 'under 1%' : Math.round(v * 100) + '%';
  const list = (a, word = 'and') => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ` ${word} ` + a[a.length - 1];
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const money = v => '$' + (Math.round(v / 1000) * 1000).toLocaleString('en-US');
  const upper = s => s[0].toUpperCase() + s.slice(1);
  const tone = (low, high) => low > 0 ? 'up' : high < 0 ? 'down' : 'flat';
  const lowerInBoth = id => { const g = D.gaps['all|all|all'][id], a = D.us_ads.all[id]; return !!g && g[2] < 0 && a[2] < 0; };

  function setup() {
    $('country').innerHTML = '<option value="all">All countries</option>' + D.countries.map(c => `<option>${esc(c.name)}</option>`).join('');
    const q = new URLSearchParams(location.hash.slice(1));
    for (const k of ['country', 'role', 'exp']) if (q.has(k)) { $(k).value = q.get(k); if (!$(k).value) $(k).value = 'all'; }
    (q.get('know') || '').split(',').filter(s => label[s]).forEach(s => known.add(s));
    for (const k of ['country', 'role', 'exp']) $(k).addEventListener('change', draw);
    $('profile').addEventListener('submit', e => e.preventDefault());
    $('know').addEventListener('click', e => {
      const id = e.target.dataset.skill;
      if (id) known.has(id) ? known.delete(id) : known.add(id);
      else if (e.target.classList.contains('toggle')) allChips = !allChips;
      else return;
      draw();
      const again = id ? $('know').querySelector(`[data-skill="${id}"]`) : $('know').querySelector('.toggle');
      if (again) again.focus();
    });
    $('gaps').addEventListener('click', e => { if (e.target.classList.contains('more')) { allRows = !allRows; draw(); $('gaps').querySelector('.more').focus(); } });
  }

  function draw() {
    const country = $('country').value, role = $('role').value, exp = $('exp').value;
    const q = new URLSearchParams({country, role, exp}); if (known.size) q.set('know', [...known].join(','));
    history.replaceState(null, '', '#' + q);
    const covered = country === 'all' || (people[country] || 0) >= D.rules.min_country, place = covered ? country : 'all';
    const here = D.demand[`${country}|${role}`], local = !!here && country !== 'all';
    const s = {country, role, exp, covered, place, cells: D.gaps[`${place}|${role}|${exp}`], demand: here || D.demand[`all|${role}`]};
    s.ads = `${ADS[role]} ads ${local ? 'in ' + the(country) : 'worldwide'}`;
    s.skills = D.skills.map(k => ({...k, c: s.cells[k.id], share: s.demand[k.id] || 0})).sort((a, b) => b.share - a.share);
    chips(s); answer(s); gaps(s); pay(s); trend(s);
  }

  function chips(s) {
    const shown = allChips ? s.skills : s.skills.filter((k, i) => i < 7 || known.has(k.id));
    $('know').innerHTML = shown.map(k => `<button type="button" aria-pressed="${known.has(k.id)}" data-skill="${k.id}">${esc(k.label)}</button>`).join('')
      + `<button type="button" class="toggle" aria-expanded="${allChips}">${allChips ? 'Show fewer' : `${s.skills.length - shown.length} more`}</button>`;
  }

  /* A skill is suggested for pay if both sources show higher pay, the gap is clear and large enough in this group,
     and enough ads for the role name it. The gaps of the suggested skills cannot be told apart, so demand sets the order.
     Skills that are about equally common start with those whose gap is also clear within the role (advice_order in decide.py). */
  function supported(s) {
    const clearInRole = k => s.role !== 'all' && D.role_alone[s.role][k.id][1] > 0;
    const found = s.skills.filter(k => k.evidence === 'Two sources agree' && !known.has(k.id) && k.c && k.c[7]
      && k.c[1] > 0 && k.c[0] >= D.rules.worthwhile && k.share >= D.rules.common);
    const close = k => k.share > found[0].share - D.rules.close;
    return [...found.filter(k => close(k) && clearInRole(k)), ...found.filter(k => close(k) && !clearInRole(k)), ...found.filter(k => !close(k))];
  }

  function answer(s) {
    const best = supported(s), b = best[0], asked = s.skills.filter(k => !known.has(k.id));
    const first = b ? asked.filter(k => (k.share >= BASIC || k.share >= Math.max(0.25, 2 * b.share)) && !best.includes(k) && !lowerInBoth(k.id)).slice(0, 3)
      : asked.filter(k => k.share >= RARE && !lowerInBoth(k.id)).slice(0, 3);
    const names = a => list(a.map(k => `${k.label} (${share(k.share)})`)), short = k => k.label.replace(/^(Apache|Microsoft) /, '');
    const tied = best.filter(k => Math.max(...best.map(o => o.share)) - k.share < D.rules.close).slice(0, 2);       // named about as often, so equally good
    const payLine = b && (tied.length === 1
      ? `People who use it earn about ${Math.round(b.c[0] * 100)}% more than similar people (likely ${range(b.c[1], b.c[2])}). ${share(b.share)} of ${s.ads} ask for it.`
      : `Users earn more than similar people: ${tied.map(k => `${short(k)} ${pct(k.c[0])} (likely ${range(k.c[1], k.c[2])})`).join(', ')}. ${list([...new Set(tied.map(k => share(k.share)))])} of ${s.ads} ask for them.`);
    let title, lines;
    if (first.length && b) {
      title = `Start with ${list(first.map(short), 'or')}`;
      lines = [`${upper(s.ads)} name ${first.length > 1 ? 'these' : 'it'} most: ${names(first)}. If you know ${first.length > 1 ? 'one' : 'it'}, mark it in step 2.`,
        `<b>Then ${esc(list(tied.map(short), 'or'))}.</b> ${esc(payLine)}`];
    } else if (b) {
      title = `Look at ${list(tied.map(short), 'or')} next`;
      lines = [esc(payLine)];
    } else if (first.length) {
      title = `${first[0].share >= 0.25 ? 'Start with' : 'Consider'} ${list(first.map(short), 'or')}`;
      lines = [`None of the skills you are missing is both linked to higher pay in the two sources and common in these ads. So this follows demand: ${esc(s.ads)} most often ask for ${esc(names(first))}.`];
    } else {
      title = 'You have the skills that ads ask for most';
      lines = ['Going deeper, a project or a new role may do more for you than another tool.'];
    }

    const lower = first.filter(k => D.us_ads[s.role][k.id][2] < 0);
    if (lower.length) lines.splice(1, 0, esc(`US ${ADS[s.role]} ads that name ${list(lower.map(k => `${short(k)} (${pct(D.us_ads[s.role][k.id][0])})`), 'or')} offer less than similar ads. ${lower.length > 1 ? 'They help' : 'It helps'} you qualify, not earn more.`));

    // How sure is it?
    let sure = 'Medium for demand, low for pay', evidence = [];
    if (b) {
      const alone = k => s.place === 'all' ? 2 : (D.clear_alone[s.place] || {})[k.id] || 0, ads = k => D.us_ads[s.role][k.id];
      const own = k => s.role === 'all' ? null : D.role_alone[s.role][k.id];
      const solid = k => alone(k) === 2 && ads(k)[1] > 0 && s.covered && (!own(k) || own(k)[1] > 0);
      sure = tied.every(solid) ? 'Medium' : 'Low to medium';
      const figure = g => `${pct(g[0])} (${range(g[1], g[2])})`;
      evidence.push(`US ${ADS[s.role]} ads: ${tied.map(k => `${short(k)} ${figure(ads(k))}${ads(k)[1] > 0 ? '' : ', not clear'}`).join('; ')}.`);
      if (s.role !== 'all') evidence.push(`${upper(ROLES[s.role])} alone, in the survey: ${tied.map(k => `${short(k)} ${figure(own(k))}${own(k)[1] > 0 ? '' : ', not clear'}`).join('; ')}.`);
      if (!s.covered) evidence.push(`It cannot be checked for ${the(s.country)}.`);
      else if (s.place !== 'all') evidence.push(`${upper(the(s.place))} alone: ${tied.map(k => `${short(k)} ${alone(k) === 2 ? 'clear' : alone(k) ? 'only weakly clear' : 'not clear'} (${k.c[5]} users among ${k.c[6]} people)`).join('; ')}. The page therefore also uses answers from other countries.`);
    } else evidence.push(`Demand is based on ${s.demand.ads.toLocaleString('en-US')} ads from 2023.`);
    $('advice').innerHTML = `<p class="big">${esc(title)}</p>${lines.map(l => `<p>${l}</p>`).join('')}<p class="sure"><b>Confidence:</b> ${sure.toLowerCase()}</p>`;

    // The other options, and why they are not first
    const reason = k => k.evidence === 'Sources disagree' ? 'higher pay in the survey, lower in US ads'
      : !k.c[7] ? 'not enough answers in this group' : k.c[1] <= 0 ? 'the pay gap is not clear here'
      : k.share < D.rules.common ? `higher pay (${pct(k.c[0])}), but ${k.share < 0.01 ? 'fewer than 1%' : `only ${share(k.share)}`} of ads name it` : 'higher pay in the survey, not clear in US ads';
    const others = s.skills.filter(k => !best.includes(k) && !known.has(k.id) && k.c && (/^Best supported/.test(k.decision) || (k.c[7] && k.c[1] > 0)));
    const parts = [['How sure is this?', evidence.map(esc)]];
    if (best.length > tied.length) parts.push(['Just as good for pay', [esc(best.slice(tied.length).map(k => `${k.label} (${pct(k.c[0])}, ${share(k.share)} of ads)`).join(', ')) + '. The gaps cannot be told apart, so the skills that ads name most come first.']]);
    if (others.length) parts.push(['Not first, because', others.map(k => `${esc(k.label)}: ${esc(reason(k))}.`)]);
    $('why').innerHTML = '<h2>Why this answer?</h2>'
      + (s.covered ? '' : `<p class="warn">Only ${people[s.country]} data professionals from ${esc(the(s.country))} answered the survey, and ${D.rules.min_country} are needed. Pay gaps on this page are for all countries together.</p>`)
      + `<div class="reasons">${parts.map(([head, text]) => `<div><b>${head}</b>${text.map(t => `<p>${t}</p>`).join('')}</div>`).join('')}</div>`;
  }

  function gaps(s) {
    const everyone = s.place === 'all' && s.role === 'all' && s.exp === 'all';
    const who = `${ROLES[s.role]}${s.exp === 'all' ? '' : ` with ${s.exp === '10+' ? '10 or more' : s.exp.replace('-', ' to ')} years`}${s.place === 'all' ? '' : ' in ' + the(s.place)}`;
    $('gaptitle').textContent = `Pay gap by skill, for ${who}`;
    $('gaphow').innerHTML = `<b>How to read this:</b> ${everyone ? '<i class="swatch" style="background:var(--raw)"></i>all users against all others. ' : ''}<i class="swatch up"></i>people who use the skill against similar people who do not. The thin line is the likely range. If it crosses the upright “same pay” line, there may be no gap.`;
    const x = v => (Math.max(LEFT, Math.min(RIGHT, v)) - LEFT) / (RIGHT - LEFT) * 100, box = (a, b) => `left:${x(Math.min(a, b))}%;width:${Math.max(Math.abs(x(b) - x(a)), .4)}%`;
    const clear = s.skills.filter(k => k.c && k.c[7]).sort((a, b) => b.c[0] - a.c[0]);
    const groups = [['Higher pay', clear.filter(k => k.c[1] > 0)], ['No clear gap', clear.filter(k => k.c[1] <= 0 && k.c[2] >= 0)], ['Lower pay', clear.filter(k => k.c[2] < 0)],
      ['Not enough answers in this group', s.skills.filter(k => k.c && !k.c[7])], ['Not in the survey: gap in US ' + ADS[s.role] + ' ads', s.skills.filter(k => !k.c)]];
    const short = new Set([...groups[0][1].slice(0, 6), ...s.skills.filter(k => k.c && k.c[7]).slice(0, 3)].map(k => k.id));
    let html = '<div class="row head"><span></span><span></span><span>Pay gap</span><span>Likely range</span><span>Named in ads</span></div>', hidden = 0;
    for (const [title, items] of groups) {
      const shown = allRows ? items : items.filter(k => short.has(k.id));
      hidden += items.length - shown.length;
      if (!shown.length) continue;
      html += `<h3>${title}</h3>`;
      for (const k of shown) {
        const c = k.c ? (k.c[7] ? k.c : null) : D.us_ads[s.role][k.id], kind = c && tone(c[1], c[2]);
        const tip = !k.c ? `US ${ADS[s.role]} ads that name ${k.label}` : `${k.label}: ${k.c[5].toLocaleString('en-US')} users among ${k.c[6].toLocaleString('en-US')} data professionals ${s.place === 'all' ? 'in all countries' : 'in ' + the(s.place)}`;
        html += `<div class="row" data-tip="${esc(tip)}"><span class="name">${esc(k.label)}${known.has(k.id) ? '<span class="tag">you have this</span>' : ''}</span><span class="track">`
          + (c ? `${everyone && k.raw != null ? `<i class="raw" style="${box(0, k.raw)}"></i>` : ''}<i class="bar ${kind}" style="${box(0, c[0])}"></i><i class="likely" style="${box(c[1], c[2])}"></i>` : '')
          + `<i class="zero" style="left:${x(0)}%"></i></span><span class="gap ${kind || 'flat'}-text">${c ? pct(c[0]) : ''}</span>`
          + `<span class="range">${c ? range(c[1], c[2]) : 'no figure'}</span><span class="ads">${share(k.share)}</span></div>`;
      }
    }
    $('gaps').innerHTML = html + `<div class="row head"><span></span><span class="track" style="height:22px"><i style="left:${x(0)}%;transform:translateX(-50%);white-space:nowrap">same pay</i></span></div>`
      + `<button type="button" class="more" aria-expanded="${allRows}">${allRows ? 'Show fewer skills' : `Show ${hidden} more skills`}</button>`
      + `<p class="small">Similar means: same country, role, experience, education, company size and other skills. Ads: ${s.demand.ads.toLocaleString('en-US')} ${esc(s.ads)} that list skills, 2023.</p>`;
  }

  function pay(s) {
    const get = (r, e) => D.pay[`${s.country}|${r}|${e}`], where = s.country === 'all' ? '' : ' in ' + the(s.country);
    const hit = [[s.role, s.exp], ['all', s.exp], [s.role, 'all'], ['all', 'all']].find(([r, e]) => get(r, e) && get(r, e)[2] != null);
    if (!hit) { $('pay').innerHTML = `<p>Not enough data. At least ${D.rules.min_pay} employees are needed; ${esc(the(s.country))} has ${get('all', 'all')[0]}.</p>`; return; }
    const [n, , median, low, high, p25, p75, ppp] = get(...hit), group = `${ROLES[hit[0]]}${hit[1] === 'all' ? '' : ` with ${hit[1]} years`}${where}`;
    $('pay').innerHTML = `<p class="figure">${money(median)} a year</p><p>is the middle value for ${n.toLocaleString('en-US')} ${esc(group)}. Half earn between ${money(p25)} and ${money(p75)}.</p>`
      + (hit[0] === s.role && hit[1] === s.exp ? '' : '<p class="small">Too few people match your exact profile, so this is the closest larger group.</p>')
      + (ppp && s.country !== 'all' && s.country !== 'United States' ? `<p>Prices differ too: it buys about what ${money(ppp)} buys in the United States.</p>` : '')
      + `<p class="small">Likely range of the middle value: ${money(low)} to ${money(high)}. Employees only, yearly pay before tax in June 2026 US dollars.</p>`;
  }

  function trend(s) {
    const t = D.index[s.country], ict = D.ict[s.country];
    const context = ict ? `<p class="small">Background from Eurostat: ICT specialists, a much wider group, made up ${ict[0]}% of online job ads in ${esc(the(s.country))} in the third quarter of 2026 and ${ict[1]}% a year earlier.</p>` : '';
    if (!t) {
      const covered = list(Object.keys(D.index).map(the));
      $('trend').innerHTML = `<p>${s.country === 'all' ? 'Choose a country to see its trend.' : `There is no data-job index for ${esc(the(s.country))}, so the trend is unknown.`} The index covers ${covered}.</p>${context}`; return;
    }
    const down = /lower/.test(t.direction), kind = /same/.test(t.direction) ? 'flat' : down ? 'down' : 'up', colour = `var(--${kind})`;
    const words = kind === 'flat' ? 'about the same as a year ago' : `${/slightly/.test(t.direction) ? 'slightly ' : ''}${down ? 'fewer' : 'more'} than a year ago`;
    const past = t.values.length, total = past + t.forecast.length, now = t.values[past - 1], end = t.forecast.length - 1;
    const W = 480, H = 210, L = 32, R = 4, T = 10, B = 26, top = Math.ceil(Math.max(...t.values, ...t.high) / 50) * 50;
    const x = i => L + (W - L - R) * i / (total - 1), y = v => T + (H - T - B) * (1 - v / top);
    const path = a => a.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('');
    let g = '';
    for (let v = 0; v <= top; v += 50) g += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`;
    t.weeks.forEach((w, i) => { if (i === 0 || w.slice(0, 4) !== t.weeks[i - 1].slice(0, 4)) g += `<text x="${x(i)}" y="${H - 6}">${w.slice(0, 4)}</text>`; });
    const band = [[x(past - 1), y(now)], ...t.high.map((v, i) => [x(past + i), y(v)]), ...t.low.map((v, i) => [x(past + i), y(v)]).reverse()];
    g += `<path d="${path(band)}Z" fill="${colour}" opacity=".3"/><path d="${path(t.values.map((v, i) => [x(i), y(v)]))}" fill="none" stroke="${colour}" stroke-width="2.5"/>`
      + `<line id="cross" y1="${T}" y2="${H - B}" stroke="var(--ink2)" visibility="hidden"/><rect id="hit" x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}" fill="transparent"/>`;
    const monthly = t.weeks.map((w, i) => [w, t.values[i]]).filter((r, i, a) => i === a.length - 1 || r[0].slice(0, 7) !== a[i + 1][0].slice(0, 7)).slice(-13);
    $('trend').innerHTML = `<p class="figure ${kind}-text">${pct(t.year)}</p><p>${upper(words)} in ${esc(the(s.country))}. None of the models I tested could predict this reliably, so the best guess for the next 12 weeks is no change: ${Math.round(t.forecast[end])}, likely ${Math.round(t.low[end])} to ${Math.round(t.high[end])}.</p>`
      + `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Weekly index of data-job ads in ${esc(the(s.country))} since 2023, now ${Math.round(now)}">${g}</svg>`
      + `<p class="small">Indeed job ads for data and analytics, 100 = February 2020. Shaded: likely range of the next 12 weeks. It covers all data jobs, not one skill.</p>`
      + `<details><summary>Show the last 13 months as a table</summary><div class="scroll"><table><tr><th>Week starting</th><th>Index</th></tr>${monthly.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')}</table></div></details>${context}`;
    const hit = $('hit'), cross = $('cross');
    hit.addEventListener('pointermove', e => {
      const r = hit.getBoundingClientRect(), i = Math.max(0, Math.min(total - 1, Math.round((e.clientX - r.left) / r.width * (total - 1))));
      cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); cross.setAttribute('visibility', 'visible');
      tip(e, i < past ? `Week of ${t.weeks[i]}: ${t.values[i]}` : `Forecast for ${t.f_weeks[i - past]}: ${t.forecast[i - past]} (${t.low[i - past]} to ${t.high[i - past]})`);
    });
    hit.addEventListener('pointerleave', () => { cross.setAttribute('visibility', 'hidden'); $('tip').hidden = true; });
  }

  function tip(e, text) {
    const t = $('tip'); t.textContent = text; t.hidden = false;
    t.style.left = Math.min(e.clientX + 12, innerWidth - t.offsetWidth - 8) + 'px'; t.style.top = Math.max(8, e.clientY - t.offsetHeight - 10) + 'px';
  }
  document.addEventListener('pointermove', e => {
    if (e.target.id === 'hit') return;
    const row = e.target.closest && e.target.closest('[data-tip]');
    row ? tip(e, row.dataset.tip) : $('tip').hidden = true;
  });
  setup(); draw();
})();
