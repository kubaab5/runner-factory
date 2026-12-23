// one comma: "let's eat grandma"
const DUR=18.6;
function pan(x,y,r,k){if(k<=0)return;g.save();g.translate(x,y+(1-eo(k))*500);g.rotate(r);g.lineCap='round';g.strokeStyle='#5a3218';g.lineWidth=34;g.beginPath();g.moveTo(0,60);g.lineTo(0,250);g.stroke();g.fillStyle='#22262c';g.beginPath();g.arc(0,-60,130,0,7);g.fill();g.fillStyle='#3b424c';g.beginPath();g.arc(0,-60,104,0,7);g.fill();g.strokeStyle='rgba(255,255,255,.25)';g.lineWidth=10;g.beginPath();g.arc(0,-60,86,3.5,4.6);g.stroke();g.fillStyle='#e8b98a';g.beginPath();g.ellipse(0,170,44,36,0,0,7);g.fill();g.restore()}
function hearts(t,t0){F(70,400);g.textAlign='center';g.textBaseline='middle';for(let i=0;i<7;i++){const q=(t-t0)*.6-i*.13;if(q>0&&q<1){g.globalAlpha=1-q;g.fillText('❤️',210+i*110+Math.sin(q*8+i)*24,680-q*420);g.globalAlpha=1}}}
function world(t){
  const tg=t>=8.3,e2=t>=16;
  const a=tg?0:io(P(t,5.6,.3));const m={a,f:0,j:0,lx:0,ly:.7,w:0};
  if(!tg&&t>=1.05&&a<.5){m.w=io(P(t,1.05,.15));m.ly=.5}
  if(tg&&t<11.1){m.w=1;m.ly=.5}if(tg&&t>=11.1&&!e2)m.j=io(P(t,11.1,.35));if(e2){m.w=io(P(t,16.1,.15));m.ly=.5}
  if(tg)bgd('#38b0f0','#1c6fc4');else bgd(hx('#ff9ec4','#dc2d2d',a),hx('#c65b9b','#6e1019',a));rays(t);
  potato(W/2,560,1.0,m,t);
  if(!tg)pan(860,520+Math.sin(t*9)*14*a,.25+Math.sin(t*9)*.16*a,P(t,5.6,.3));if(e2)pan(860,520,.2,P(t,16.7,.3));
  if(m.j)hearts(t,11.2);
  if(!tg)chat(false,t,()=>{let y=PY+290;bubble('Dinner is ready, dear 🍲',false,y);y+=120;const b=bubble("let's eat grandma",true,y,{k:.35+.65*P(t,0,.18),mine:'#c9efc0'});
    if(t>1&&t<2.7){const k=back(P(t,1,.2));g.strokeStyle='#ff2d2d';g.lineWidth=11;g.beginPath();g.ellipse(b.x+b.w/2,b.y+b.h/2,(b.w/2+26)*k,82*k,-.03,0,7);g.stroke()}
    y+=122;if(t>2.6&&t<3.3)typing(y,t);bubble('eat WHO?',false,y,{k:P(t,3.3,.18)});
    y+=122;bubble('I have a frying pan.',false,y,{k:P(t,5.6,.18)});y+=122;bubble('And I was a boxer.',false,y,{k:P(t,6.5,.18),c:'#ffd6d1'});
    const k=P(t,4.1,.2)*(1-P(t,5.35,.15));if(k>0){g.save();g.fillStyle=`rgba(20,20,20,${.45*k})`;g.fillRect(PX,PY,PW,PH);g.globalAlpha=k;g.fillStyle='#fff';rr(W/2-350,PY+400,700,230,40);g.fill();g.fillStyle='#c62828';F(58,800);g.textAlign='center';g.textBaseline='middle';g.fillText('Too late to edit',W/2,PY+475);g.fillStyle='#555';F(42,500);g.fillText('15 minutes have passed',W/2,PY+555);g.restore()}
  },t>2.6&&t<3.3?'typing…':'online');
  else chat(true,t,()=>{let y=PY+290;bubble('Dinner is ready, dear 🍲',false,y);y+=120;const ok=t>=10.6;const s=ok?"let's eat, grandma":"let's eat grandma";
    const b=bubble(s,true,y,{mine:'#e1ffc7',k:ok?.6+.4*P(t,10.6,.2):1});
    if(ok){F(46,500);const cx=b.x+36+g.measureText("let's eat").width+6,q=P(t,10.6,.9);if(q<1){g.strokeStyle=`rgba(255,45,45,${1-q})`;g.lineWidth=12;g.beginPath();g.arc(cx,b.y+64,30+q*70,0,7);g.stroke()}F(30,500);g.fillStyle='#4a7a52';g.textAlign='right';g.textBaseline='middle';g.globalAlpha=P(t,10.7,.2);g.fillText('edited',b.x+b.w,y+26);g.globalAlpha=1}
    y+=145;if(t>11.4&&t<12)typing(y,t);bubble('Coming! I baked a pie 🥧',false,y,{k:P(t,12,.18)});
    y+=122;bubble('yay! I love cooking\nmy grandma and pies',true,y+60,{k:P(t,14.2,.2),mine:'#e1ffc7'});
    popup(t,9.35,10.15,['✏️  Edit','🗑  Delete'],PX+PW-40,PY+690,420,[0,9.95])},t>11.4&&t<12?'typing…':'online');
  if(t<2.6)title('You forgot','ONE comma',1);if(t>16)title('You forgot','ANOTHER comma',P(t,16,.2));
  if(!tg)cap('SOME APPS: 15 MINUTES',4.1,t,'#14181f','#fff');else if(t<10.7)cap('TELEGRAM',8.4,t,'#fff','#1c6fc4');else if(t<15.9)cap('48 HOURS TO EDIT ✏️',10.7,t,'#fff','#1c6fc4');
  tapAt(t,[[9.05,PX+PW-250,PY+365],[9.9,PX+PW-300,PY+518]])}
window.draw=T=>film(T,{rw:[7.4,8.3,.9],shake:[[1,18],[3.3,14],[4.1,14],[5.6,26],[6.5,22],[16,22],[16.7,18]],zoom:[1,16]});
