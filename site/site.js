// Draws the formulas with KaTeX, a few milliseconds at a time so the page stays responsive, and marks the current section.
(() => {
  const go = () => {
    const all = [...document.querySelectorAll('.m,.dm')], M = {'\\unit': '\\,\\mathrm{#1}', '\\textmu': '\\text{µ}', '\\sixsp': '\\,', '\\texteuro': '\\text{€}'};
    const hash = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1))); let i = 0;
    const step = () => {
      const t = performance.now();
      while (i < all.length && performance.now() - t < 25) {
        const e = all[i++], tex = e.textContent;
        try { katex.render(tex, e, {displayMode: e.className === 'dm', macros: {...M}, throwOnError: true, strict: false}); e.classList.add('k') } catch (x) { e.textContent = tex; e.classList.add('texfail'); console.error('formula', tex, x.message) }
      }
      if (i < all.length) setTimeout(step); else { if (innerWidth < 900) document.querySelectorAll('.m .base').forEach(x => { if (x.offsetWidth > x.closest('p,li,td,div,figcaption').clientWidth) x.closest('.m').classList.add('long') }); document.documentElement.dataset.math = 'done'; if (hash && scrollY < 10 + hash.offsetTop * 2) hash.scrollIntoView() }
    }; step();
  };
  if (document.querySelector('.m,.dm')) { const k = document.getElementById('katex'); window.katex ? go() : k && k.addEventListener('load', go) }
  const marks = document.getElementById('marks'); if (marks) marks.onclick = () => marks.setAttribute('aria-pressed', document.body.classList.toggle('allmarks'));
  const toc = document.querySelector('.toc details'); if (toc && innerWidth <= 1020) toc.open = false;
  const ln = new Map([...document.querySelectorAll('.toc li a')].map(a => [a.hash.slice(1), a])); let cur;
  if (ln.size && innerWidth > 1020) { const hs = [...document.querySelectorAll('.prose h2[id],.prose h3[id]')]; let w = 0;
    const f = () => { w = 0; let a; for (const h of hs) { if (h.getBoundingClientRect().top > 140) break; a = h } const n = a && ln.get(a.id); if (n !== cur) { cur && cur.classList.remove('at'); cur = n; if (n) { n.classList.add('at'); const b = document.querySelector('.toc'), y = n.offsetTop; if (y < b.scrollTop + 60 || y > b.scrollTop + b.clientHeight - 60) b.scrollTop = y - 200 } } };
    addEventListener('scroll', () => { w = w || requestAnimationFrame(f) }, {passive: true}); f() }
})();
