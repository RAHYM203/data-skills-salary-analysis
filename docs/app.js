/* Results come from data.js, written by src/skillpay/dashboard.py. */
(() => {
  const D = window.SKILLPAY, $ = id => document.getElementById(id);
  const skill = Object.fromEntries(D.skills.map(s => [s.id, s]));
  const count = Object.fromEntries(D.countries.map(c => [c.name, c.n]));
  const ROLES = {all: 'data professionals', analyst: 'data analysts', scientist: 'data scientists', engineer: 'data engineers'};
  const ADS = {all: 'data-job', analyst: 'analyst', scientist: 'data scientist', engineer: 'data engineer'};
  const BASIC = 0.50, RARE = 0.10, MAX = 0.32;   // basic = named in half of the ads; rare = in fewer than one in ten; MAX = end of the chart axis
  const word = g => !g || g[0] == null ? 'not asked' : g[1] > 0 ? 'higher pay' : g[2] < 0 ? 'lower pay' : 'unclear';
  const overall = (k, role) => `Survey, all roles: ${word(D.gaps['all|all|all'][k.id])}. US ${ADS[role]} ads: ${word(D.us_ads[role][k.id])}`;
  const known = new Set();
  const lowerInBoth = k => { const g = D.gaps['all|all|all'][k.id], a = D.us_ads.all[k.id]; return !!g && g[2] < 0 && a[2] < 0; };
  const the = c => /^(United|Netherlands|Philippines|Czech R)/.test(c) ? 'the ' + c : c;
  const pct = v => { const r = Math.round(Math.abs(v) * 100); return r === 0 && Math.abs(v) >= 0.0005 ? (v > 0 ? '+' : '−') + (Math.abs(v) * 100).toFixed(1) + '%' : (r === 0 ? '' : v > 0 ? '+' : '−') + r + '%'; };
  const share = v => v == null ? 'no data' : v < 0.01 ? 'under 1%' : Math.round(v * 100) + '%';
  const list = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const money = v => (Math.round(v / 1000) * 1000).toLocaleString('en-US');

  function setup() {
    $('country').innerHTML = '<option value="all">All countries</option>' + D.countries.map(c => `<option>${esc(c.name)}</option>`).join('');
    $('know').innerHTML = [...D.skills].sort((a, b) => D.demand['all|all'][b.id] - D.demand['all|all'][a.id])
      .map(s => `<button type="button" aria-pressed="false" data-skill="${s.id}">${esc(s.label)}</button>`).join('');
    const q = new URLSearchParams(location.hash.slice(1));
    for (const k of ['country', 'role', 'exp']) if (q.has(k)) { $(k).value = q.get(k); if (!$(k).value) $(k).value = 'all'; }
    (q.get('know') || '').split(',').filter(s => skill[s]).forEach(s => known.add(s));
    $('know').addEventListener('click', e => {
      const s = e.target.dataset.skill; if (!s) return;
      known.has(s) ? known.delete(s) : known.add(s); draw();
    });
    for (const k of ['country', 'role', 'exp']) $(k).addEventListener('change', draw);
    $('controls').addEventListener('submit', e => e.preventDefault());
  }

  function draw() {
    const country = $('country').value, role = $('role').value, exp = $('exp').value;
    document.querySelectorAll('#know button').forEach(b => b.setAttribute('aria-pressed', known.has(b.dataset.skill)));
    $('knowcount').textContent = known.size ? `(${known.size} chosen)` : '(choose to leave them out of the answer)';
    const q = new URLSearchParams({country, role, exp}); if (known.size) q.set('know', [...known].join(','));
    history.replaceState(null, '', '#' + q);
    const covered = country === 'all' || (count[country] || 0) >= D.rules.min_country;
    const place = covered ? country : 'all';
    const cells = D.gaps[`${place}|${role}|${exp}`];
    const adsHere = D.demand[`${country}|${role}`], ads = adsHere || D.demand[`all|${role}`];
    const s = {country, role, exp, covered, place, cells, ads, adsLocal: !!adsHere || country === 'all'};
    answer(s); gaps(s); pay(s); trend(s);
  }

  /* A skill is suggested for pay only if its gap is clear and large enough, the decision guide supports it,
     and enough ads for this country and role name it. The gaps of the suggested skills cannot be told
     apart, so demand decides the order. */
  function supported(s) {
    return D.skills.filter(k => /^(Best supported|Supported in)/.test(k.decision) && !known.has(k.id) && s.cells[k.id])
      .map(k => ({...k, c: s.cells[k.id], ads: s.ads[k.id] || 0}))
      .filter(k => k.c[7] && k.c[1] > 0 && k.c[0] >= D.rules.worthwhile && k.ads >= D.rules.useful)
      .sort((a, b) => b.ads - a.ads);
  }

    function payNote(k, s) {
    const c = s.cells[k.id], [gap, low, high] = D.us_ads[s.role][k.id];
    const survey = !c ? 'Pay: not in the survey' : !c[7] ? 'Pay: not enough survey answers' : c[1] > 0 ? `Pay in the survey: ${pct(c[0])}` : c[2] < 0 ? `Pay in the survey: lower (${pct(c[0])})` : 'Pay in the survey: no clear difference';
    const ads = low > 0 ? pct(gap) : high < 0 ? `lower (${pct(gap)}). The data does not say why; it does not mean that the skill lowers pay` : 'no clear difference';
    return `${survey}. In US ${ADS[s.role]} ads: ${ads}`;
  }

  function answer(s) {
    const best = supported(s), adsWhere = `${ADS[s.role]} ads ${s.adsLocal && s.country !== 'all' ? 'in ' + the(s.country) : 'worldwide'}`;
    const asked = D.skills.filter(k => !known.has(k.id)).map(k => ({...k, ads: s.ads[k.id] || 0})).sort((a, b) => b.ads - a.ads);
    const basics = !best.length ? [] : asked.filter(k => (k.ads >= BASIC || k.ads >= Math.max(0.25, 2 * best[0].ads)) && !best.some(b => b.id === k.id));
    const first = basics.filter(k => !lowerInBoth(k)).slice(0, 3), also = basics.filter(lowerInBoth);
    const names = a => list(a.map(k => `${esc(k.label)} (${share(k.ads)})`)), labels = a => list(a.map(k => esc(k.label)));
    const items = a => '<ul>' + a.map(k => `<li><b>${esc(k.label)}</b>, in ${share(k.ads)} of ads. ${esc(payNote(k, s))}.</li>`).join('') + '</ul>';
    const exact = (D.pay[`${s.country}|${s.role}|${s.exp}`] || [0, 0])[1];
    const group = s.country === 'all' && s.role === 'all' && s.exp === 'all' ? '' : ` ${exact.toLocaleString('en-US')} survey ${exact === 1 ? 'answer matches' : 'answers match'} all your choices.`;
    let h = '';
    if (!s.covered) h += `<p class="warn"><b>Not enough data for ${esc(the(s.country))}.</b> There are ${count[s.country]} survey answers from data professionals there; this page needs ${D.rules.min_country}. Pay differences below are for all countries together.</p>`;
    if (best.length) {
      const b = best[0], [gap, low, high, , , cu, cn] = b.c;
      const rare = b.ads < RARE;
      h += first.length ? `<h2>First ${labels(first)}, ${rare ? 'later perhaps' : 'then'} ${esc(b.label)}</h2>` : `<h2>${rare ? 'Optional' : 'Next'}: ${esc(b.label)}</h2>`;
      if (first.length) h += `<p><b>What employers ask for most</b> in ${esc(adsWhere)}:</p>${items(first)}<p class="small">Already know ${first.length > 1 ? 'them' : 'it'}? Tick ${first.length > 1 ? 'them' : 'it'} in the list above to remove ${first.length > 1 ? 'them' : 'it'} from this answer.</p><p><b>For higher pay: ${esc(b.label)}.</b> `;
      else h += '<p><b>Pay.</b> ';
      h += `People who use ${esc(b.label)} earn about <b>${Math.round(gap * 100)}% more</b> than similar people who do not. The likely range is ${pct(low)} to ${pct(high)}. This is an average difference between groups, not a prediction for one person.</p>`;
      h += `<p><b>Demand.</b> ${share(b.ads)} of ${esc(adsWhere)} name it${rare ? ', so it matters mainly if you want to move towards more technical work' : ''}.</p>`;
      if (also.length) h += `<p><b>Also asked for:</b> ${names(also)}. ${also.length > 1 ? 'They go' : 'It goes'} with lower pay in both the survey and US ads, so ${also.length > 1 ? 'they are' : 'it is'} not a suggestion for pay.</p>`;
      const alone = s.place === 'all' || ((D.clear_alone[s.place] || {})[b.id] === 2), [adGap, adLow] = D.us_ads[s.role][b.id], two = adLow > 0;
      const weak = (D.clear_alone[s.place] || {})[b.id] === 1;
      const why = [two ? `US ${ADS[s.role]} ads point the same way${adGap < gap / 2 ? ', but show only' : ' and show'} ${pct(adGap)}.` : `The survey shows it, but US ${ADS[s.role]} ads show no clear difference.`];
      if (!s.covered) why.push(`It cannot be checked for ${the(s.country)}.`);
      else if (s.place !== 'all') why.push(alone ? `The survey answers from ${the(s.place)} show it even without other countries (${cu} users among ${cn} people in all data roles).`
        : weak ? `The survey answers from ${the(s.place)} point the same way on their own, but not strongly (${cu} users among ${cn} people in all data roles).`
        : `${the(s.place).replace(/^t/, 'T')} has too few answers to show it alone (${cu} users among ${cn} people in all data roles), so the number leans on other countries.`);
      if (s.role !== 'all' && !(D.role_alone[s.role] || []).includes(b.id)) why.push(`${ROLES[s.role][0].toUpperCase() + ROLES[s.role].slice(1)} alone do not show it clearly, so the number leans on other roles.`);
      h += `<p><b>Confidence: ${alone && two && s.covered && (s.role === 'all' || D.role_alone[s.role].includes(b.id)) ? 'medium' : 'low to medium'}.</b> ${esc(why.join(' '))}${group}</p>`;
      if (best.length > 1) h += `<p><b>Similar pay difference:</b> ${names(best.slice(1))}. These differences cannot be told apart, so the skill that ads name most comes first.</p>`;
    } else {
      const reason = k => {
        const c = s.cells[k.id];
        if (k.evidence === 'Sources disagree') return 'the survey shows higher pay, but US job ads show lower pay';
        if (!c[7]) return 'not enough survey answers in this group';
        if (c[1] <= 0) return `not clear here, the likely range (${pct(c[1])} to ${pct(c[2])}) includes zero`;
        return `goes with higher pay (${pct(c[0])}), but ${share(s.ads[k.id] || 0).replace(/^under/, 'fewer than').replace(/^(\d)/, 'only $1')} of ${esc(adsWhere)} name it`;
      };
      const other = D.skills.filter(k => !known.has(k.id) && s.cells[k.id] && (/^Best supported/.test(k.decision) || (s.cells[k.id][7] && s.cells[k.id][1] > 0)));
      const next = asked.filter(k => !other.includes(k) && !lowerInBoth(k) && k.ads >= RARE).slice(0, 4);
      h += next.length ? `<h2>Most asked for: ${labels(next.slice(0, 2))}</h2>` : '<h2>You already know the skills that ads ask for most</h2>';
      if (next.length) h += `<p>No skill you are missing goes clearly with higher pay <i>and</i> is often asked for here. So start with what ${esc(adsWhere)} ask for most:</p>${items(next)}`;
      if (other.length) h += `<p><b>Other skills linked with higher pay, and why they are not first:</b></p><ul>${other.map(k => `<li><b>${esc(k.label)}:</b> ${reason(k)}.</li>`).join('')}</ul>`;
      if (next.length) h += `<p><b>Confidence:</b> medium for demand (${s.ads.ads.toLocaleString('en-US')} ads, from 2023), low for pay.${group}</p>`;
    }
    $('answer').innerHTML = h;
  }

  function gaps(s) {
    const where = s.place === 'all' ? 'all countries' : the(s.place), who = ROLES[s.role] + (s.exp === 'all' ? '' : `, ${s.exp} years`);
    $('gapsub').textContent = `${who[0].toUpperCase() + who.slice(1)}, ${where}. Adjusted for country, role, experience, company size and other skills.`;
    const rows = D.skills.map(k => ({...k, c: s.cells[k.id], ads: s.ads[k.id]}));
    const groups = [
      ['Higher pay', rows.filter(k => k.c && k.c[7] && k.c[1] > 0)],
      ['No clear difference', rows.filter(k => k.c && k.c[7] && k.c[1] <= 0 && k.c[2] >= 0)],
      ['Lower pay', rows.filter(k => k.c && k.c[7] && k.c[2] < 0)],
      ['Not enough data in this group', rows.filter(k => k.c && !k.c[7])],
      ['Not in the survey', rows.filter(k => !k.c)],
    ];
    const pos = v => 50 + 50 * Math.max(-1, Math.min(1, v / MAX));
    const scale = [-.3, -.15, 0, .15, .3].map(v => `<span style="left:${pos(v)}%">${v ? pct(v) : '0'}</span>`).join('');
    let h = `<div class="row head"><span>Skill</span><span class="scale">${scale}</span><span>Difference (likely range)</span><span>Named in ads</span></div>`;
    for (const [title, items] of groups) {
      if (!items.length) continue;
      items.sort((a, b) => (b.c && b.c[0] != null ? b.c[0] : -9) - (a.c && a.c[0] != null ? a.c[0] : -9) || (b.ads || 0) - (a.ads || 0));
      const fold = title === 'No clear difference' || (title.startsWith('Not enough') && items.length > 3), open = title === 'No clear difference' && innerWidth > 680;
      h += fold ? `<details${open ? ' open' : ''}><summary><h3>${title} (${items.length} skills)</h3></summary>` : `<h3>${title}</h3>`;
      if (title === 'Not in the survey') h += '<p class="small">The survey does not ask about these. The number shown is the gap in advertised pay in US ' + ADS[s.role] + ' ads.</p>';
      for (const k of items) {
        const survey = !!k.c, ok = survey ? k.c[7] : true;
        const [gap, low, high] = survey ? k.c : D.us_ads[s.role][k.id];
        const cls = low > 0 ? 'up' : high < 0 ? 'down' : 'flat';
        const n = survey ? `${k.c[5].toLocaleString('en-US')} users of ${k.c[6].toLocaleString('en-US')}, all roles` : `US ${ADS[s.role]} ads`;
        const tip = ok ? `${k.label}: ${pct(gap)}, likely range ${pct(low)} to ${pct(high)}` : `${k.label}: fewer than ${D.rules.min_users} users or non-users in the country, role or experience group`;
        h += `<div class="row" data-tip="${esc(tip)}"><span class="name">${esc(k.label)}<span class="tag">${known.has(k.id) ? 'You know this' : esc(overall(k, s.role))}</span></span>`
          + (ok ? `<span class="track"><i class="z"></i><i class="r ${cls}" style="left:${pos(low)}%;width:${pos(high) - pos(low)}%"></i><i class="d ${cls}" style="left:${pos(gap)}%"></i></span>` : '<span class="track"></span>')
          + `<span class="val">${ok ? `<b>${pct(gap)}</b> (${pct(low)} to ${pct(high)})` : 'Not enough data'}<small>${n}</small></span>`
          + `<span class="ads">${share(k.ads)}<small>of ${ADS[s.role]} ads</small></span></div>`;
      }
      if (fold) h += '</details>';
    }
    $('gaps').innerHTML = h + `<p class="small">Users are counted for ${s.place === 'all' ? 'all countries' : esc(the(s.place)) + ', all roles'}. Ads: ${s.ads.ads.toLocaleString('en-US')} ${ADS[s.role]} ads that list skills, ${s.adsLocal && s.country !== 'all' ? esc(the(s.country)) : 'worldwide'}, 2023.</p>`;
  }

  function pay(s) {
    const label = (r, e) => ROLES[r] + (e === 'all' ? ' of all experience levels' : ` with ${e} years`);
    const chain = [[s.role, s.exp], ['all', s.exp], [s.role, 'all'], ['all', 'all']];
    const get = (r, e) => D.pay[`${s.country}|${r}|${e}`];
    const hit = chain.find(([r, e]) => get(r, e) && get(r, e)[2] != null), first = get(s.role, s.exp);
    if (!hit) {
      $('pay').innerHTML = `<p>Not enough data. Pay is shown for groups of at least ${D.rules.min_pay} employees${s.country === 'all' ? '' : '; there are ' + get('all', 'all')[0] + ' in ' + esc(the(s.country))}.</p>`; return;
    }
    const [n, , med, low, high, p25, p75, ppp] = get(...hit), exact = hit[0] === s.role && hit[1] === s.exp;
    $('pay').innerHTML = (exact ? '' : `<p class="warn">Not enough data for your exact group (${first ? first[0] : 0} employees; at least ${D.rules.min_pay} are needed). Showing ${label(...hit)} instead.</p>`)
      + `<p><span class="big">${money(med)} USD a year</span> is the middle value for ${n.toLocaleString('en-US')} ${label(...hit)}${s.country === 'all' ? '' : ' in ' + esc(the(s.country))}.</p>`
      + `<p class="sub">Half of them earn between ${money(p25)} and ${money(p75)}. The likely range of the middle value is ${money(low)} to ${money(high)}. Total yearly pay of employees before tax, survey answers 2023 to 2026, in June 2026 prices. Self-employed people are not included.</p>`
      + (ppp && s.country !== 'all' && s.country !== 'United States' ? `<p class="sub">Prices differ between countries: this pay buys about as much as <b>${money(ppp)} USD</b> would buy in the United States.</p>` : '');
  }

  function trend(s) {
    const t = D.index[s.country], ict = D.ict[s.country];
    const context = ict ? `<p class="small">Context from Eurostat: ICT specialists made up ${ict[0]}% of online job ads in ${esc(the(s.country))} in the third quarter of 2026, ${ict[1]}% a year earlier. ICT specialists are a much wider group than data professionals, and this statistic is still under development.</p>` : '';
    if (!t) {
      $('trend').innerHTML = `<p>${s.country === 'all' ? 'Choose a country to see its trend.' : `Not enough data: there is no data-job index for ${esc(the(s.country))}.`} The index covers ${list(Object.keys(D.index).map(the))}.${s.country === 'all' ? '' : ' Whether data jobs are growing there is unknown.'}</p>` + context; return;
    }
    const text = t.direction === 'about the same' ? `Data jobs advertised in ${the(s.country)} are about the same as a year ago`
      : `${/lower/.test(t.direction) ? 'Fewer' : 'More'} data jobs are advertised in ${the(s.country)} than a year ago`.replace(/^(Fewer|More)/, w => /slightly/.test(t.direction) ? 'Slightly ' + w.toLowerCase() : w);
    const now = t.values[t.values.length - 1], end = t.forecast.length - 1;
    const W = innerWidth > 680 ? 800 : 400, H = innerWidth > 680 ? 270 : 240, L = 36, R = 12, T = 14, B = 28, m = t.values.length, total = m + t.forecast.length;
    const top = Math.ceil(Math.max(...t.values, ...t.high) / 20) * 20, x = i => L + (W - L - R) * i / (total - 1), y = v => T + (H - T - B) * (1 - v / top);
    const line = a => a.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('');
    let g = '';
    for (let v = 0; v <= top; v += top > 120 ? 40 : 20) g += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`;
    t.weeks.forEach((w, i) => { if (i === 0 || w.slice(0, 4) !== t.weeks[i - 1].slice(0, 4)) g += `<text x="${x(i)}" y="${H - 6}">${w.slice(0, 4)}</text>`; });
    const band = [[x(m - 1), y(now)], ...t.high.map((v, i) => [x(m + i), y(v)]), ...t.low.map((v, i) => [x(m + i), y(v)]).reverse()];
    g += `<path d="${line(band)}Z" fill="var(--accent)" opacity=".2"/><path d="${line(t.values.map((v, i) => [x(i), y(v)]))}" fill="none" stroke="var(--accent)" stroke-width="2"/>`;
    g += `<path d="${line([[x(m - 1), y(now)], ...t.forecast.map((v, i) => [x(m + i), y(v)])])}" fill="none" stroke="var(--accent)" stroke-width="2" stroke-dasharray="5 4"/>`;
    g += `<line id="cross" y1="${T}" y2="${H - B}" stroke="var(--zero)" visibility="hidden"/><rect id="hit" x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}" fill="transparent"/>`;
    const monthly = t.weeks.map((w, i) => [w, t.values[i]]).filter((r, i, a) => i === a.length - 1 || r[0].slice(0, 7) !== a[i + 1][0].slice(0, 7)).slice(-13);
    $('trend').innerHTML = `<p><b>${esc(text)}</b> (${pct(t.year)}, average of the last four weeks). The forecast for 12 weeks from now is about ${Math.round(t.forecast[end])} (likely range ${Math.round(t.low[end])} to ${Math.round(t.high[end])}); it is ${Math.round(now)} now, which means ${Math.abs(Math.round(100 - now))}% ${now < 100 ? 'fewer' : 'more'} ads than in February 2020.</p>`
      + `<p class="sub">Indeed job ads for data and analytics, 1 February 2020 = 100. Dashed line: forecast. Shaded: likely range.</p>`
      + `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(text)}. Index now ${Math.round(now)}.">${g}</svg>`
      + `<p class="small">${t.model === 'last value' ? 'No model predicted this country reliably better than "no change", so the forecast is "no change".' : 'The forecast model beat a "no change" guess when tested on past data, also in the last year.'} The index covers all data jobs, not single skills. It shows change over time, not how many jobs there are.</p>`
      + `<details><summary class="small">Show the last 13 months as a table</summary><div class="scroll"><table><tr><th>Week starting</th><th>Index</th></tr>${monthly.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')}</table></div></details>` + context;
    const hitbox = $('hit'), cross = $('cross');
    hitbox.addEventListener('pointermove', e => {
      const box = hitbox.getBoundingClientRect(), i = Math.max(0, Math.min(total - 1, Math.round((e.clientX - box.left) / box.width * (total - 1))));
      cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); cross.setAttribute('visibility', 'visible');
      show(e, i < m ? `Week of ${t.weeks[i]}: ${t.values[i]}` : `Forecast for ${t.f_weeks[i - m]}: ${t.forecast[i - m]} (${t.low[i - m]} to ${t.high[i - m]})`);
    });
    hitbox.addEventListener('pointerleave', () => { cross.setAttribute('visibility', 'hidden'); $('tip').hidden = true; });
  }

  function show(e, text) {
    const tip = $('tip'); tip.textContent = text; tip.hidden = false;
    tip.style.left = Math.min(e.clientX + 12, innerWidth - tip.offsetWidth - 8) + 'px'; tip.style.top = Math.max(8, e.clientY - tip.offsetHeight - 10) + 'px';
  }
  document.addEventListener('pointermove', e => {
    if (e.target.id === 'hit') return;
    const row = e.target.closest && e.target.closest('.track'), host = row && row.parentElement;
    host && host.dataset.tip ? show(e, host.dataset.tip) : $('tip').hidden = true;
  });
  setup(); draw();
})();
