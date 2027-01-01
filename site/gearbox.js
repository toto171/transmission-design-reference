// Schematic six-speed layshaft gearbox. Ratios come from the page; gear sizes follow from them and an assumed input pair.
{
const c=document.getElementById('box'),x=c.getContext('2d'),D=JSON.parse(c.dataset.box),I=D.ratios,ICM=1.5,A=220,YM=150,YL=372;
const $=i=>document.getElementById(i),still=matchMedia('(prefers-reduced-motion: reduce)');
const at={3:[262,56],2:[372,62],1:[526,70],5:[640,52],6:[794,48]},IN=[96,58];
const sleeves=[{x:196,g:{4:-1,3:1}},{x:470,g:{2:-1,1:1}},{x:732,g:{5:-1,6:1}}].map(s=>({...s,p:0}));
const rad=i=>{const q=i/ICM,o=A*q/(1+q);return[o,A-o]};
let gear=1,rpm=3000,run=!still.matches,tin=0,tl=0,tout=0,wout=1/I[0],og={1:0,2:0,3:0,5:0,6:0},flow=0,last=0,W=0,H=0;
const steel=['#3f4650','#d9dee4','#7d8791'],brass=['#7a5208','#ffe09a','#d39a25'],dull=['#39404a','#a9b1ba','#636c76'];
function cyl(X,w,y,r,th,n,col,helix){
  const g=x.createLinearGradient(0,y-r,0,y+r);g.addColorStop(0,col[0]);g.addColorStop(.32,col[1]);g.addColorStop(.62,col[2]);g.addColorStop(1,col[0]);
  x.fillStyle=g;x.fillRect(X,y-r,w,2*r);if(!n)return;
  x.save();x.beginPath();x.rect(X,y-r,w,2*r);x.clip();x.strokeStyle=col[0];
  for(let k=0;k<n;k++){const a=th+k*2*Math.PI/n,b=a+helix;if(Math.cos(a)<-.1&&Math.cos(b)<-.1)continue;
    if(Math.cos(a)<0||Math.cos(b)<0)continue;x.lineWidth=.8+2.6*Math.cos(a);x.beginPath();x.moveTo(X,y+r*Math.sin(a));x.lineTo(X+w,y+r*Math.sin(b));x.stroke()}
  x.restore();x.fillStyle='rgba(0,0,0,.28)';x.fillRect(X+w-3,y-r,3,2*r)}
function draw(){
  x.setTransform(c.width/1000,0,0,c.height/560,0,0);x.clearRect(0,0,1000,560);
  // casing and oil
  x.fillStyle='#860b1e';x.beginPath();x.moveTo(58,0);x.lineTo(610,0);x.quadraticCurveTo(700,2,760,60);x.lineTo(880,92);x.lineTo(900,92);x.lineTo(900,208);x.lineTo(880,214);x.lineTo(868,556);x.lineTo(58,556);x.closePath();x.fill();
  x.fillStyle='#5b0412';x.fillRect(44,0,14,560);
  const d=gear===4,on=k=>k===gear;
  cyl(0,176,YM,17,0,0,steel);cyl(176,824,YM,13,0,0,gear?steel:dull);cyl(70,790,YL,17,0,0,d?dull:steel);
  const [ro,rl]=[A/(1+ICM),A-A/(1+ICM)];
  cyl(IN[0],IN[1],YL,rl,tl,Math.round(rl/5),d?steel:brass,-.16);cyl(IN[0],IN[1],YM,ro,tin,Math.round(ro/5),brass,.24);
  for(const k in at){const[X,w]=at[k],[o,l]=rad(I[k-1]),m=on(+k)?brass:steel;cyl(X,w,YL,l,tl,Math.round(l/5),m,-.16);cyl(X,w,YM,o,og[k],Math.round(o/5),m,.16*l/o)}
  for(const s of sleeves)cyl(s.x+s.p*20,38,YM,44,tout,22,s.g[gear]?brass:dull,0);
  // oil in front of the lower gears
  x.fillStyle='rgba(224,38,62,.5)';x.fillRect(58,486,812,70);x.fillStyle='rgba(255,190,198,.8)';x.fillRect(58,485,812,2.5);
  // torque path
  x.beginPath();x.moveTo(0,YM);
  if(!d){const i=IN[0]+IN[1]/2,g=at[gear][0]+at[gear][1]/2;x.lineTo(i,YM);x.lineTo(i,YL);x.lineTo(g,YL);x.lineTo(g,YM)}
  x.lineTo(1000,YM);x.lineJoin='round';x.lineWidth=5;x.strokeStyle='rgba(40,0,6,.55)';x.stroke();x.lineWidth=3.2;x.setLineDash([16,12]);x.lineDashOffset=-flow;x.strokeStyle='#fff';x.stroke();x.setLineDash([]);
}
function step(t){
  const dt=Math.min(.05,(t-last)/1000||0);last=t;let moving=false;
  for(const s of sleeves){const to=s.g[gear]||0;if(Math.abs(to-s.p)>.01){s.p+=(to-s.p)*Math.min(1,dt*9);moving=true}else s.p=to}
  const target=1/I[gear-1];wout+=(target-wout)*Math.min(1,dt*6);
  if(run){const w=rpm/3000*1.5*dt;tin+=w;tl-=w/ICM;tout+=w*wout;for(const k in og)og[k]+=w/I[k-1];flow+=rpm/3000*70*dt}
  draw();req=run||moving?requestAnimationFrame(step):0}
let req=0;const go=()=>{if(!req){last=performance.now();req=requestAnimationFrame(step)}};
const f=(n,d=0)=>n.toLocaleString('en-GB',{maximumFractionDigits:d,minimumFractionDigits:d});
function read(){const i=I[gear-1];$('r-i').textContent=f(i,2)+' : 1';$('r-n').textContent=f(rpm/i)+' rpm';$('r-t').textContent=f(D.torque*i)+' N m';$('rpm-v').textContent=f(rpm)+' rpm';
  $('r-p').textContent=gear===4?'Fourth is direct: the input shaft is locked to the output shaft and the countershaft only idles.':`Torque goes down to the countershaft, along it, and up through the gear ${gear} pair.`;
  document.querySelectorAll('.gears button').forEach(b=>b.setAttribute('aria-pressed',+b.value===gear));go()}
document.querySelectorAll('.gears button').forEach(b=>b.onclick=()=>{gear=+b.value;if(still.matches){for(const s of sleeves)s.p=s.g[gear]||0}read()});
$('rpm').oninput=e=>{rpm=+e.target.value;read()};
$('run').onclick=()=>{run=!run;lab();go()};const lab=()=>$('run').textContent=run?'Pause':'Turn the shafts';
const fit=new ResizeObserver(()=>{const r=Math.min(2,devicePixelRatio||1);W=c.clientWidth;H=c.clientHeight;c.width=W*r;c.height=H*r;draw()});fit.observe(c);
const seen=new IntersectionObserver(e=>{if(!e[0].isIntersecting){cancelAnimationFrame(req);req=0}else go()});seen.observe(c);
lab();read();
}
