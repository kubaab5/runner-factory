s=open('scene.html').read()
a=s.index('const c='); b=s.index("const MSG='"); lib=s[a:b]
def r(x,y,n=1):
    global lib
    assert lib.count(x)>=1,x; lib=lib.replace(x,y)
r(',DUR=20.4','')
r("const blink=(t%3.1>2.98)?.1:1","const blink=m.sl?0:(t%3.1>2.98)?.1:1")
# wide eyes for fear, closed eyes for sleep, character parts
r("g.ellipse(0,0,56,60*sq*(m.j>.5?.85:1),0,0,7)","g.ellipse(0,0,56+(m.w||0)*8,Math.max(.1,60*sq*(m.j>.5?.85:1)+(m.w||0)*12),0,0,7)")
r("g.arc(m.lx*18,m.ly*20,25,0,7)","g.arc(m.lx*18,m.ly*20,25-(m.w||0)*11,0,7)")
r("g.fillStyle='#fff';g.beginPath();g.arc(m.lx*18-8,m.ly*20-9,8,0,7);g.fill();g.restore();","g.fillStyle='#fff';g.beginPath();g.arc(m.lx*18-8,m.ly*20-9,(m.w||0)>.5?4:8,0,7);g.fill();g.restore();if(m.sl){g.strokeStyle='#3a2412';g.lineWidth=10;g.beginPath();g.arc(0,-12,40,.35,Math.PI-.35);g.stroke()}")
r("g.lineWidth=9;g.strokeStyle='#201a16';rr(-68,-66,136,130,38);g.stroke();","if(KIND==='boss'){g.lineWidth=9;g.strokeStyle='#201a16';rr(-68,-66,136,130,38);g.stroke()}if(KIND==='gran'){g.lineWidth=8;g.strokeStyle='#b8860b';g.beginPath();g.arc(0,0,70,0,7);g.stroke()}")
r("g.lineWidth=20;g.strokeStyle='#4b3015';const an","g.lineWidth=KIND==='gran'?13:20;g.strokeStyle=KIND==='gran'?'#e8e4dc':'#4b3015';const an")
r("g.strokeStyle='#201a16';g.lineWidth=9;g.beginPath();g.moveTo(-10,-68);g.lineTo(10,-68);g.stroke();","if(KIND!=='friend'){g.strokeStyle=KIND==='gran'?'#b8860b':'#201a16';g.lineWidth=9;g.beginPath();g.moveTo(-10,-68);g.lineTo(10,-68);g.stroke()}if(KIND==='friend')cap3();if(m.w>.5&&m.a<.5){g.fillStyle='#4a0f0c';g.beginPath();g.ellipse(0,104,30,38,0,0,7);g.fill();g.restore();return}")
i=lib.index("  g.fillStyle='#27324a'"); j=lib.index("  // body")
suit=lib[i:j]
lib=lib[:i]+"  if(KIND==='boss'){"+suit+"}\n  if(KIND==='gran'){bun();g.fillStyle='#8e5aa8';g.beginPath();g.moveTo(-330,420);g.bezierCurveTo(-330,240,-190,205,0,205);g.bezierCurveTo(190,205,330,240,330,420);g.fill();g.fillStyle='#fff';for(let k=-4;k<=4;k++){g.beginPath();g.arc(k*31,246-k*k*2.2,15,0,7);g.fill()}}\n"+lib[j:]
r("  // hair\n  g.strokeStyle","  if(KIND==='gran'){g.save();body();g.clip();g.fillStyle='#e9e6df';g.beginPath();g.moveTo(-260,-300);g.lineTo(260,-300);g.lineTo(230,-90);g.bezierCurveTo(140,-190,60,-215,0,-190);g.bezierCurveTo(-60,-215,-140,-190,-230,-90);g.fill();g.restore()}\n  if(KIND==='boss')g.strokeStyle")
r("for(const k of[-2,-1,0,1,2]){g.beginPath();g.moveTo(-10+k*19","if(KIND==='boss')for(const k of[-2,-1,0,1,2]){g.beginPath();g.moveTo(-10+k*19")
r("else{g.strokeStyle='#4a2410'","else if(m.sl){const o=16+10*Math.sin(t*2.6);g.fillStyle='#4a0f0c';g.beginPath();g.ellipse(0,100,26,o,0,0,7);g.fill()}\n  else{g.strokeStyle='#4a2410'")
r("g.fillText('Boss',PX+168","g.fillText(NAME,PX+168")
lib+='''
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
'''
open('lib.js','w').write(lib)
