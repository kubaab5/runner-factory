const c=document.getElementById('c'),g=c.getContext('2d'),W=1080,H=1920;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),P=(t,a,d)=>cl((t-a)/d),eo=x=>1-(1-x)**3,io=x=>x*x*(3-2*x),back=x=>{const s=1.9;return 1+(s+1)*(x-1)**3+s*(x-1)**2};
const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
const F=(s,w=600)=>g.font=`${w} ${s}px Inter,"Noto Color Emoji",sans-serif`;
const mix=(a,b,k)=>a+(b-a)*k;
let seed=1;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
// mood: anger, fear(suspicion), joy each 0..1
function potato(x,y,s,m,t){
  g.save();g.translate(x,y);const br=Math.sin(t*2.6)*.012;g.scale(s*(1-br+m.a*.03),s*(1+br));
  if(m.a>.5)g.translate(Math.sin(t*70)*5*m.a,Math.cos(t*61)*3*m.a);
  // suit
  if(KIND==='boss'){  g.fillStyle='#27324a';g.beginPath();g.moveTo(-330,420);g.bezierCurveTo(-330,240,-190,205,0,205);g.bezierCurveTo(190,205,330,240,330,420);g.fill();
  g.fillStyle='#f4f1e8';g.beginPath();g.moveTo(-85,205);g.lineTo(85,205);g.lineTo(0,400);g.fill();
  g.fillStyle='#c62828';g.beginPath();g.moveTo(-26,215);g.lineTo(26,215);g.lineTo(17,255);g.lineTo(36,420);g.lineTo(-36,420);g.lineTo(-17,255);g.fill();
  g.fillStyle='#1b2437';g.beginPath();g.moveTo(-90,200);g.lineTo(-15,420);g.lineTo(-150,420);g.lineTo(-140,215);g.fill();g.beginPath();g.moveTo(90,200);g.lineTo(15,420);g.lineTo(150,420);g.lineTo(140,215);g.fill();
}
  if(KIND==='gran'){bun();g.fillStyle='#8e5aa8';g.beginPath();g.moveTo(-330,420);g.bezierCurveTo(-330,240,-190,205,0,205);g.bezierCurveTo(190,205,330,240,330,420);g.fill();g.fillStyle='#fff';for(let k=-4;k<=4;k++){g.beginPath();g.arc(k*31,246-k*k*2.2,15,0,7);g.fill()}}
  if(KIND==='ex'){g.fillStyle='#7a2e1d';g.beginPath();g.moveTo(0,-318);g.bezierCurveTo(250,-330,300,-90,268,120);g.bezierCurveTo(262,260,300,330,250,400);g.lineTo(-250,400);g.bezierCurveTo(-300,330,-262,260,-268,120);g.bezierCurveTo(-300,-90,-250,-330,0,-318);g.fill();g.fillStyle='#e0457b';g.beginPath();g.moveTo(-250,430);g.bezierCurveTo(-230,250,-150,205,0,205);g.bezierCurveTo(150,205,230,250,250,430);g.fill()}
  if(KIND==='bro'){g.fillStyle='#1c1c22';g.beginPath();g.moveTo(-400,430);g.bezierCurveTo(-390,230,-210,190,0,190);g.bezierCurveTo(210,190,390,230,400,430);g.fill();g.strokeStyle='#ffcf3a';g.lineWidth=20;g.beginPath();g.arc(0,190,130,.35,Math.PI-.35);g.stroke()}
  // body
  const body=()=>{g.beginPath();g.moveTo(-20,-270);g.bezierCurveTo(130,-290,225,-150,212,10);g.bezierCurveTo(205,150,130,240,5,238);g.bezierCurveTo(-140,238,-215,130,-208,-10);g.bezierCurveTo(-200,-160,-130,-262,-20,-270)};
  const R=mix(204,226,m.a),G=mix(152,88,m.a),B=mix(92,60,m.a);
  body();const gr=g.createRadialGradient(-80,-130,30,0,0,320);gr.addColorStop(0,`rgb(${R+34},${G+38},${B+34})`);gr.addColorStop(.6,`rgb(${R},${G},${B})`);gr.addColorStop(1,`rgb(${R-66},${G-56},${B-40})`);g.fillStyle=gr;g.fill();
  g.save();body();g.clip();g.fillStyle='rgba(90,50,20,.33)';for(const[a,b,w]of[[-150,-60,15],[130,-190,13],[165,70,17],[-120,150,14],[60,195,12],[-60,-225,11],[10,-205,8]]){g.beginPath();g.ellipse(a,b,w,w*.6,.5,0,7);g.fill()}g.restore();
  if(KIND==='gran'){g.save();body();g.clip();g.fillStyle='#e9e6df';g.beginPath();g.moveTo(-260,-300);g.lineTo(260,-300);g.lineTo(230,-90);g.bezierCurveTo(140,-190,60,-215,0,-190);g.bezierCurveTo(-60,-215,-140,-190,-230,-90);g.fill();g.restore()}
  if(KIND==='boss')g.strokeStyle='#4b3015';g.lineWidth=11;g.lineCap='round';if(KIND==='boss')for(const k of[-2,-1,0,1,2]){g.beginPath();g.moveTo(-10+k*19,-262);g.quadraticCurveTo(-5+k*26,-305,18+k*34,-316+Math.abs(k)*9);g.stroke()}
  if(KIND==='ex'){g.save();body();g.clip();g.fillStyle='#8e3a25';g.beginPath();g.moveTo(-260,-320);g.lineTo(260,-320);g.lineTo(235,-60);g.bezierCurveTo(170,-170,60,-190,-20,-235);g.bezierCurveTo(-90,-170,-170,-150,-232,-40);g.fill();g.restore()}
  if(KIND==='bro'){g.save();body();g.clip();g.fillStyle='#2b1a10';g.beginPath();g.moveTo(-240,20);g.bezierCurveTo(-150,60,-110,36,0,40);g.bezierCurveTo(110,36,150,60,240,20);g.lineTo(240,300);g.lineTo(-240,300);g.fill();g.restore()}
  // eyes
  const blink=m.sl?0:(t%3.1>2.98)?.1:1,sq=mix(1,.5,Math.max(m.a,m.f*.8))*blink;
  for(const e of[-1,1]){g.save();g.translate(e*78,-62);g.fillStyle='#fff';g.beginPath();g.ellipse(0,0,56+(m.w||0)*8,Math.max(.1,60*sq*(m.j>.5?.85:1)+(m.w||0)*12),0,0,7);g.fill();g.save();g.clip();g.fillStyle='#1a120b';g.beginPath();g.arc(m.lx*18,m.ly*20,25-(m.w||0)*11,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(m.lx*18-8,m.ly*20-9,(m.w||0)>.5?4:8,0,7);g.fill();g.restore();if(m.sl){g.strokeStyle='#3a2412';g.lineWidth=10;g.beginPath();g.arc(0,-12,40,.35,Math.PI-.35);g.stroke()}
    if(KIND==='ex'){g.strokeStyle='#1a120b';g.lineWidth=8;for(const k of[0,1,2]){g.beginPath();g.moveTo(e*(28+k*13),-50+k*14);g.lineTo(e*(48+k*19),-78+k*17);g.stroke()}}if(KIND==='boss'){g.lineWidth=9;g.strokeStyle='#201a16';rr(-68,-66,136,130,38);g.stroke()}if(KIND==='gran'){g.lineWidth=8;g.strokeStyle='#b8860b';g.beginPath();g.arc(0,0,70,0,7);g.stroke()}
    g.lineWidth=KIND==='gran'?13:20;g.strokeStyle=KIND==='gran'?'#e8e4dc':'#4b3015';const an=mix(mix(-.05,.5,m.a),-.22,m.j)*-e+(m.f&&e>0?-.18*m.f:0);g.rotate(an);g.beginPath();g.moveTo(-50,-92+m.a*24-(e>0?m.f*20:0));g.quadraticCurveTo(0,-108+m.a*26-(e>0?m.f*26:0),50,-92+m.a*24-(e>0?m.f*20:0));g.stroke();g.restore()}
  if(KIND==='boss'||KIND==='gran'){g.strokeStyle=KIND==='gran'?'#b8860b':'#201a16';g.lineWidth=9;g.beginPath();g.moveTo(-10,-68);g.lineTo(10,-68);g.stroke()}if(KIND==='friend')cap3();if(m.w>.5&&m.a<.5){g.fillStyle='#4a0f0c';g.beginPath();g.ellipse(0,104,30,38,0,0,7);g.fill();g.restore();return}
  // mouth
  if(m.a>.5){g.fillStyle='#4a0f0c';const o=34+Math.abs(Math.sin(t*16))*34;g.beginPath();g.ellipse(0,98,80,o,0,0,7);g.fill();g.fillStyle='#fff';g.save();g.clip();g.fillRect(-90,98-o-6,180,22);g.restore()}
  else if(m.sl){const o=16+10*Math.sin(t*2.6);g.fillStyle='#4a0f0c';g.beginPath();g.ellipse(0,100,26,o,0,0,7);g.fill()}
  else{g.strokeStyle=KIND==='ex'?'#d0214f':KIND==='bro'?'#e9b48e':'#4a2410';g.lineWidth=KIND==='ex'?18:12;g.beginPath();const cv=mix(-6,56,m.j)-m.f*22;g.moveTo(-62,92+(m.j?-10:0));g.quadraticCurveTo(0,92+cv,62,92-m.f*10);g.stroke()}
  if(m.a>.5){g.fillStyle='rgba(255,255,255,.85)';for(const e of[-1,1])for(let k=0;k<3;k++){const q=(t*1.6+k/3)%1;g.globalAlpha=(1-q)*.8;g.beginPath();g.arc(e*(215+q*85),-120-q*85+Math.sin(k+t*5)*9,17+q*25,0,7);g.fill()}g.globalAlpha=1}
  g.restore()}
const PX=70,PY=770,PW=940,PH=900;
function bubble(txt,right,y,o={}){ // y = bottom
  F(46,500);const lines=txt.split('\n'),w=Math.max(...lines.map(l=>g.measureText(l).width))+72,h=lines.length*60+40,x=right?PX+PW-36-w:PX+36,k=o.k??1;
  if(k<=0)return{x,y:y-h,w,h};g.save();const ox=right?x+w:x;g.translate(ox,y);g.scale(back(k),back(k));g.translate(-ox,-y);g.globalAlpha=(o.alpha??1)*cl(k*3);
  g.fillStyle=o.c||(right?o.mine:'#fff');rr(x,y-h,w,h,34);g.fill();if(right){g.beginPath();g.moveTo(x+w-34,y);g.lineTo(x+w+14,y);g.quadraticCurveTo(x+w-4,y-10,x+w-4,y-44);g.fill()}else{g.beginPath();g.moveTo(x+34,y);g.lineTo(x-14,y);g.quadraticCurveTo(x+4,y-10,x+4,y-44);g.fill()}
  g.fillStyle=o.tc||'#111';if(o.it)g.font=`italic 500 42px Inter,"Noto Color Emoji"`;g.textBaseline='middle';g.textAlign='left';lines.forEach((l,i)=>g.fillText(l,x+36,y-h+52+i*60));g.restore();return{x,y:y-h,w,h}}
function typing(y,t){g.fillStyle='#fff';rr(PX+36,y-92,170,92,34);g.fill();for(let i=0;i<3;i++){g.fillStyle='#8a94a0';g.beginPath();g.arc(PX+82+i*39,y-46-Math.max(0,Math.sin(t*9-i*.9))*13,11,0,7);g.fill()}}
function chat(tg,t,body,status){
  g.save();g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=50;g.shadowOffsetY=18;g.fillStyle=tg?'#8fc3e6':'#e6e0d4';rr(PX,PY,PW,PH,56);g.fill();g.restore();
  g.save();rr(PX,PY,PW,PH,56);g.clip();
  if(tg){const q=g.createLinearGradient(PX,PY,PX+PW,PY+PH);q.addColorStop(0,'#7db9e8');q.addColorStop(1,'#a9d8c4');g.fillStyle=q;g.fillRect(PX,PY,PW,PH)}
  g.fillStyle=tg?'rgba(255,255,255,.16)':'rgba(120,100,70,.08)';for(let i=0;i<60;i++){const x=PX+(i*173)%PW,y=PY+160+(i*269)%(PH-160);g.beginPath();g.ellipse(x,y,20,13,i,0,7);g.fill()}
  body();g.fillStyle=tg?'#2481cc':'#4d5a57';g.fillRect(PX,PY,PW,138);g.save();g.beginPath();g.arc(PX+98,PY+69,46,0,7);g.fillStyle='#ffe2ad';g.fill();g.clip();potato(PX+98,PY+78,.2,{a:0,f:0,j:0,lx:0,ly:0},0);g.restore();
  g.fillStyle='#fff';g.textAlign='left';g.textBaseline='alphabetic';F(50,700);g.fillText(NAME,PX+168,PY+66);F(33,500);g.globalAlpha=.85;g.fillText(status,PX+168,PY+109);g.globalAlpha=1;g.restore()}
function cap(txt,t0,t,col,ink,y=1755){const k=P(t,t0,.28);if(k<=0)return;F(74,900);const f0=Math.min(1,860/g.measureText(txt).width);F(74*f0,900);const w=g.measureText(txt).width+80;g.save();g.translate(W/2,y);g.scale(back(k),back(k));g.rotate(-.018);g.fillStyle=col;rr(-w/2,-64,w,128,30);g.fill();g.fillStyle=ink;g.textAlign='center';g.textBaseline='middle';g.fillText(txt,0,5);g.restore()}
function title(a,b,k){g.save();g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.translate(W/2,165);g.scale(back(k),back(k));[[a,-46],[b,52]].forEach(([s,y])=>{F(86,900);g.lineWidth=20;g.strokeStyle='#14181f';g.strokeText(s,0,y);g.fillStyle=y>0?'#ffd84a':'#fff';g.fillText(s,0,y)});g.restore()}

function bun(){g.fillStyle='#d9d5cc';g.beginPath();g.arc(0,-300,78,0,7);g.fill();g.strokeStyle='#bdb8ad';g.lineWidth=7;for(const q of[25,48]){g.beginPath();g.arc(0,-300,q,.3,5);g.stroke()}}
function cap3(){g.fillStyle='#3f6fd8';g.beginPath();g.moveTo(-205,-125);g.bezierCurveTo(-150,-330,60,-390,190,-330);g.bezierCurveTo(255,-300,290,-240,282,-170);g.bezierCurveTo(250,-240,215,-250,190,-235);g.bezierCurveTo(205,-200,208,-160,205,-125);g.bezierCurveTo(90,-190,-90,-190,-205,-125);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(284,-160,36,0,7);g.fill();g.save();g.lineWidth=46;g.lineCap='round';g.strokeStyle='#eef2ff';g.beginPath();g.moveTo(-200,-128);g.bezierCurveTo(-90,-196,90,-196,200,-128);g.stroke();g.restore()}
function rays(t){g.save();g.translate(W/2,560);g.rotate(t*.06);g.fillStyle='rgba(255,255,255,.09)';for(let i=0;i<12;i++){g.rotate(Math.PI/6);g.beginPath();g.moveTo(0,0);g.lineTo(-150,-1700);g.lineTo(150,-1700);g.fill()}g.restore()}
function bgd(a,b){const q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(0,0,W,H)}
const hx=(a,b,k)=>{const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),A=f(a),B=f(b);return`rgb(${A.map((v,i)=>Math.round(mix(v,B[i],k)))})`};
function tapAt(t,L){for(const[a,x,y]of L){const q=(t-a)/.45;if(q>0&&q<1){g.save();g.globalAlpha=(1-q)*.75;g.strokeStyle='#fff';g.lineWidth=14;g.beginPath();g.arc(x,y,24+q*70,0,7);g.stroke();g.globalAlpha=(1-q)*.5;g.fillStyle='#fff';g.beginPath();g.arc(x,y,36,0,7);g.fill();g.restore()}}}
function popup(t,t0,t1,rows,x,y,w,sel){const k=P(t,t0,.18)*(1-P(t,t1,.12));if(k<=0)return;g.save();g.globalAlpha=k;g.translate(x,y);g.scale(mix(.8,1,k),mix(.8,1,k));g.fillStyle='#fff';rr(-w,-rows.length*116,w,rows.length*116,30);g.fill();g.textAlign='left';g.textBaseline='middle';rows.forEach((s,i)=>{const yy=-rows.length*116+i*116;if(sel&&sel[0]===i&&t>sel[1]){g.fillStyle='#dcecfb';rr(-w+8,yy+8,w-16,100,22);g.fill()}F(44,500);g.fillStyle='#222';g.fillText(s,-w+40,yy+60)});g.restore()}
// shared camera: shakes, rewind from a to b (story runs back to c), flash
function film(T,o){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;let t=T,rew=0;if(T>=o.rw[0]&&T<o.rw[1]){rew=P(T,o.rw[0],o.rw[1]-o.rw[0]);t=mix(o.rw[0],o.rw[2],io(rew))}
 g.save();let sh=0;for(const[a,s,d]of o.shake){const q=P(T,a,d||.35);if(q>0&&q<1)sh+=s*(1-q)}let z=1;for(const a of o.zoom)z+=.05*Math.sin(P(T,a,.5)*Math.PI);
 g.translate(W/2+Math.sin(T*91)*sh,PY+Math.cos(T*83)*sh);g.scale(z+sh*.001,z+sh*.001);g.translate(-W/2,-PY);world(t);g.restore();
 if(rew>0){g.fillStyle='rgba(20,40,90,.28)';g.fillRect(0,0,W,H);seed=1+((T*60)|0)*97;for(let i=0;i<16;i++){g.fillStyle=`rgba(255,255,255,${.08+rnd()*.25})`;g.fillRect(0,rnd()*H,W,3+rnd()*22)}g.fillStyle='#fff';for(const k of[-95,45]){g.beginPath();g.moveTo(W/2+k+70,860);g.lineTo(W/2+k-40,960);g.lineTo(W/2+k+70,1060);g.fill()}F(100,900);g.textAlign='center';g.textBaseline='middle';g.fillText(o.word||'WAIT.',W/2,1150)}
 const fl=1-P(T,o.rw[1],.18);if(T>=o.rw[1]&&fl>0){g.fillStyle=`rgba(255,255,255,${fl})`;g.fillRect(0,0,W,H)}}

let TT=0;
function field(tg,txt,o={}){const y=PY+PH-128;g.fillStyle='#fff';g.fillRect(PX,y,PW,128);if(o.edit){g.fillStyle='#eef6fd';g.fillRect(PX,y-76,PW,76);g.fillStyle='#2481cc';F(36,700);g.textAlign='left';g.textBaseline='middle';g.fillText('✏️  Edit message',PX+44,y-37)}
 g.textAlign='left';g.textBaseline='middle';F(44,500);g.fillStyle=txt?'#222':'#a3acb5';g.fillText(txt||(o.edit?'':'Message'),PX+44,y+66);if(o.edit&&(TT*3%1<.6)){g.fillStyle='#2481cc';g.fillRect(PX+50+g.measureText(txt).width,y+38,5,54)}
 g.fillStyle='#2481cc';g.beginPath();g.arc(PX+PW-76,y+64,46,0,7);g.fill();g.strokeStyle=g.fillStyle='#fff';if(o.edit){g.lineWidth=11;g.lineCap='round';g.lineJoin='round';g.beginPath();g.moveTo(PX+PW-97,y+65);g.lineTo(PX+PW-82,y+81);g.lineTo(PX+PW-54,y+48);g.stroke()}else{g.beginPath();g.moveTo(PX+PW-98,y+38);g.lineTo(PX+PW-48,y+64);g.lineTo(PX+PW-98,y+90);g.lineTo(PX+PW-88,y+64);g.fill()}}
function confetti(t,t0){if(t<t0||t>t0+3)return;const C=['#ffd23b','#ff4d6d','#39d98a','#7a5cff','#fff'];seed=11;for(let i=0;i<90;i++){const x=rnd()*W,v=.5+rnd(),r=rnd()*6,k=t-t0-rnd()*.3;if(k<0)continue;g.save();g.translate(x+Math.sin(k*5+r)*30,-60+k*v*900);g.rotate(k*6+r);g.fillStyle=C[i%5];g.fillRect(-13,-8,26,16);g.restore()}}
