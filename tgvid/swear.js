// you swore at the boss; fix it before he looks
const DUR=16.4,OLD='go f██k yourself',NEW='go for it, king 👑';
function mug(x,y,r){g.save();g.translate(x,y);g.rotate(r);g.strokeStyle='#fff';g.lineWidth=20;g.beginPath();g.arc(72,0,36,-1.4,1.4);g.stroke();g.fillStyle='#fff';rr(-68,-74,140,150,22);g.fill();g.fillStyle='#e53935';F(30,900);g.textAlign='center';g.textBaseline='middle';g.fillText('#1',2,-20);g.fillText('BOSS',2,20);g.restore()}
function world(t){TT=t;
  const a=io(P(t,14.95,.2)),look=t>=7.2;const m={a,f:0,j:0,lx:0,ly:.7,w:0};
  if(!look){m.lx=t<2.1?.95:mix(.95,-.2,io(P(t,2.1,.3)));m.ly=t<2.1?-.5:-.1;m.j=t<2.1?.5:0;if(t>5.6){m.lx=mix(-.2,0,P(t,5.6,1.4));m.ly=mix(-.1,.35,P(t,5.6,1.4))}}
  else if(t<8.9){m.f=io(P(t,7.2,.3));m.lx=Math.sin((t-7.2)*5)*.5}
  else if(t<13.7)m.j=io(P(t,8.9,.3));
  else if(t<14.95){m.w=io(P(t,13.7,.12));m.ly=.5}
  const d=P(t,2.2,.4)*(1-P(t,7.2,.3));
  bgd(hx(hx2('#38b0f0','#3b2a6e',d),'#e02b2b',a),hx(hx2('#1c6fc4','#170f38',d),'#6e1019',a));rays(t);
  potato(W/2,560,1,m,t);
  if(!look)mug(mix(880,900,P(t,2.1,.3)),mix(560,650,P(t,2.1,.4)),-.12);
  if(m.j&&t>8.9){for(const e of[-1,1])for(let k=0;k<2;k++){const q=(t*.9+k/2)%1;g.fillStyle=`rgba(120,205,255,${1-q})`;g.beginPath();g.ellipse(W/2+e*(100+q*22),560+q*190,13,19,0,0,7);g.fill()}}
  const done=t>=6.75;
  const edit=t<3.75?null:t<4.75?OLD.slice(0,Math.max(4,OLD.length-Math.floor((t-3.75)/1*(OLD.length-3)))):[...NEW].slice(0,Math.max(4,4+Math.floor((t-4.85)/1.5*14))).join('');
  chat(true,t,()=>{let y=PY+275;bubble('You work this Saturday 🙂',false,y);y+=118;
    bubble(done?NEW:OLD,true,y,{mine:'#e1ffc7',k:done?.6+.4*P(t,6.75,.2):.35+.65*P(t,.1,.18)});if(done){F(30,500);g.fillStyle='#4a7a52';g.textAlign='right';g.textBaseline='middle';g.fillText('edited',PX+PW-40,y+25)}
    y+=136;if(t>8.1&&t<8.9)typing(y,t);bubble('no one ever believed in me 🥹',false,y,{k:P(t,8.9,.18)});y+=114;bubble('You are PROMOTED',false,y,{k:P(t,10.2,.18),c:'#fff3c4'});
    const y2=y+(114);bubble('bro he PROMOTED me 😂',true,y2-0,{k:P(t,12.1,.18),mine:'#e1ffc7'});
    if(t>=13.45){bubble('what an absolute id██t',true,y2+110,{k:P(t,13.45,.18),mine:'#e1ffc7'})}
    popup(t,2.95,3.65,['✏️  Edit','🗑  Delete'],PX+PW-40,PY+680,420,[0,3.5]);
    if(t<13.2||1)if(t<12)field(true,t>=3.75&&!done?edit:'',{edit:t>=3.75&&!done})
  },t>8.1&&t<8.9?'typing…':'online');
  if(t<2.05)title('You told your BOSS','to go f██k himself',1);
  if(t>=2.2&&t<7.2){const n=Math.max(1,Math.ceil(7.2-t)),q=(7.2-t)%1;g.save();g.translate(W/2,165);const s=1+.25*q*(n<4?1:.5);g.scale(s,s);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';F(76,900);g.lineWidth=20;g.strokeStyle='#14181f';const tx='HE LOOKS IN '+n;g.strokeText(tx,0,0);g.fillStyle=n<3?'#ff5252':'#fff';g.fillText(tx,0,0);g.restore();
    g.fillStyle='rgba(0,0,0,.35)';rr(190,240,700,24,12);g.fill();g.fillStyle=n<3?'#ff5252':'#ffd84a';rr(190,240,Math.max(24,700*(7.2-t)/5),24,12);g.fill()}
  if(t>=13.75)title('You sent that','to the BOSS',P(t,13.75,.18));
  confetti(t,10.2);
  if(t>=3.7&&t<6.8)cap('EDIT MESSAGE ✏️',3.7,t,'#fff','#1c6fc4');else if(t>=6.8&&t<11.8)cap('TELEGRAM: 48 HOURS TO EDIT',6.8,t,'#fff','#1c6fc4');
  tapAt(t,[[2.6,PX+PW-250,PY+345],[3.4,PX+PW-300,PY+508],[6.6,PX+PW-76,PY+PH-64]])}
function hx2(a,b,k){const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),A=f(a),B=f(b);return'#'+A.map((v,i)=>Math.round(mix(v,B[i],k)).toString(16).padStart(2,'0')).join('')}
window.draw=T=>film(T,{rw:[99,99.5,0],shake:[[.25,26],[7.2,22],[10.2,16],[13.5,14],[13.75,28],[14.95,34,1.4]],zoom:[.25,7.2,13.75]});
