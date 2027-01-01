// Site search: every word must appear in a section; titles count most. British and American spellings match each other.
(async () => {
  const q = document.getElementById('q'), out = document.getElementById('hits'), say = document.getElementById('count');
  const norm = s => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/([iy])z(e|i|a)/g, '$1s$2').replace(/centre/g, 'center').replace(/tyre/g, 'tire').replace(/gearboxes/g, 'gearbox');
  q.value = new URLSearchParams(location.search).get('q') || ''; if (!q.value) q.focus();
  let D; try { D = await (await fetch('search.json')).json() } catch { say.textContent = 'The search list did not load. Reload the page to try again.'; return }
  D.forEach(d => { d.T = norm(d.t); d.B = norm(d.x) });
  const esc = s => s.replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const run = () => {
    const w = norm(q.value).split(/[^\p{L}\p{N}.]+/u).filter(x => x.length > 1 || /\d/.test(x)); history.replaceState(null, '', q.value ? '?q=' + encodeURIComponent(q.value) : location.pathname);
    if (!w.length) { out.innerHTML = ''; say.textContent = 'Type a part, a symbol or a question.'; return }
    const st = w.map(x => x.length > 4 ? x.replace(/(ers|er|ing|es|s)$/, '') : x), r = [];
    for (const d of D) { let s = d.k === 'Sheet' ? 6 : 0, ok = true;
      for (const x of st) { const t = d.T.includes(x), n = t ? 0 : d.B.indexOf(x); if (!t && n < 0) { ok = false; break } s += t ? 10 + (d.T.startsWith(x) ? 4 : 0) : 0; let c = 0, p = -1; while (c < 8 && (p = d.B.indexOf(x, p + 1)) >= 0) c++; s += c }
      if (ok) r.push([s, d]) }
    r.sort((a, b) => b[0] - a[0]); say.textContent = r.length ? `${r.length} ${r.length === 1 ? 'place' : 'places'} found${r.length > 40 ? ', best 40 shown' : ''}` : 'Nothing found. Try one word, or a part name such as bearing.';
    const re = new RegExp('(' + st.map(x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/s(?=[eia])/g, '[sz]')).join('|') + ')', 'gi');
    out.innerHTML = r.slice(0, 40).map(([, d]) => { const p = Math.max(0, Math.min(...st.map(x => { const n = d.B.indexOf(x); return n < 0 ? 1e9 : n })) - 70), a = p > 1e8 ? 0 : p, sn = (a ? '…' : '') + d.x.slice(a, a + 230) + '…';
      return `<li><a href="${d.u}">${esc(d.t)}</a><span class="small"> ${esc(d.k)}</span><p>${esc(sn).replace(re, '<mark>$1</mark>')}</p></li>` }).join('');
  };
  q.addEventListener('input', run); q.form.addEventListener('submit', e => { e.preventDefault(); run() }); run();
})();
