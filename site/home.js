// Gear buttons and part highlighting on the home page drawing.
(() => {
  const $ = i => document.getElementById(i), svg = $('box'), D = JSON.parse(svg.parentNode.dataset.box), P = {3: 292, 2: 352, 1: 470, 5: 530, 6: 648};
  const set = g => {
    const end = 'M880,232V52M880,232V412'; $('flow').setAttribute('d', (g === 4 ? 'M-10,232H880' : `M-10,232H176V432H${P[g]}V232H880`) + end);
    svg.querySelectorAll('.loose').forEach(e => e.classList.toggle('on', +e.dataset.g === g));
    svg.querySelectorAll('.slv').forEach(e => { const m = e.dataset.m.split(' ').find(x => +x.split(':')[0] === g); e.style.transform = `translateX(${m ? 14 * m.split(':')[1] : 0}px)` });
    document.querySelectorAll('.gears button').forEach(b => b.setAttribute('aria-pressed', +b.value === g));
    const i = D.ratios[g - 1]; $('say').innerHTML = `Ratio <b class="num">${i.toFixed(2)}</b>. ${D.torque} N m in gives <b class="num">${Math.round(D.torque * i).toLocaleString('en')} N m</b> out, before losses.`;
  };
  document.querySelectorAll('.gears button').forEach(b => b.onclick = () => set(+b.value)); set(1);
  const pair = document.querySelectorAll('[data-p]'), hi = (n, on) => pair.forEach(e => e.dataset.p === n && e.classList.toggle('hi', on));
  pair.forEach(e => { for (const [a, b] of [['mouseenter', 1], ['mouseleave', 0], ['focusin', 1], ['focusout', 0]]) e.addEventListener(a, () => hi(e.dataset.p, !!b)) });
})();
