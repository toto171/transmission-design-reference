{
const $=i=>document.getElementById(i),list=$('docs'),N=40;let all=[],hits=[],shown=0;
const flat=s=>s.toLowerCase().replace(/z/g,'s'); // synchronizer and synchroniser find the same papers
const el=(t,s,a)=>{const e=document.createElement(t);if(s)e.textContent=s;Object.assign(e,a||{});return e};
function more(){const fr=document.createDocumentFragment();for(const d of hits.slice(shown,shown+N)){const li=el('li');
  if(/^https?:\/\//.test(d.u))li.append(el('a',d.t,{href:d.u,rel:'noopener'}));else li.append(el('b',d.t));
  li.append(el('span',[d.i,d.a,d.y,d.o].filter(Boolean).join(' · ')));fr.append(li)}
  list.append(fr);shown=Math.min(hits.length,shown+N);$('more').hidden=shown>=hits.length;$('count').textContent=hits.length?`${hits.length.toLocaleString('en-GB')} documents, ${shown} shown`:'No document matches. Try fewer words, or all collections.'}
function find(){const w=flat($('q').value).split(/\s+/).filter(Boolean),c=$('coll').value;
  hits=all.filter(d=>(!c||d.c===c)&&w.every(s=>d.s.includes(s)));shown=0;list.textContent='';more()}
fetch('library.json').then(r=>{if(!r.ok)throw r.status;return r.json()}).then(j=>{all=j;for(const d of all)d.s=flat([d.i,d.t,d.a,d.y].join(' '));
  $('q').value=new URLSearchParams(location.search).get('q')||'';find()}).catch(()=>{$('count').textContent='The list did not load. Reload the page, or open the CSV linked above.'});
$('q').oninput=find;$('coll').onchange=find;$('more').onclick=more;
}
