// scheduled birthday wishes: one was never cancelled
const DUR=18.4;
const WHO=[['Mom','Mar 3','#ff8a65'],['Boss','Jun 12','#5c6bc0'],['Grandma','Aug 21','#ab47bc'],['My dentist','Sep 9','#26a69a'],['Emma ❤️','Dec 24','#ec407a']];
function as(k,n,f){const a=KIND,b=NAME;KIND=k;NAME=n;f();KIND=a;NAME=b}
function list(t){g.save();g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=50;g.shadowOffsetY=18;g.fillStyle='#fff';rr(PX,PY,PW,PH,56);g.fill();g.restore();g.save();rr(PX,PY,PW,PH,56);g.clip();g.fillStyle='#2481cc';g.fillRect(PX,PY,PW,138);g.fillStyle='#fff';F(50,700);g.textAlign='left';g.textBaseline='middle';g.fillText('Scheduled messages',PX+48,PY+70);
  WHO.forEach(([n,d,c],i)=>{const k=P(t,3.35+i*.5,.2);if(k<=0)return;const y=PY+162+i*146;g.save();g.translate((1-eo(k))*500,0);g.fillStyle=c;g.beginPath();g.arc(PX+92,y+62,48,0,7);g.fill();g.fillStyle='#fff';F(46,700);g.textAlign='center';g.fillText(n[0],PX+92,y+64);g.textAlign='left';g.fillStyle='#111';F(44,700);g.fillText(n,PX+168,y+38);g.fillStyle='#7a858f';F(36,500);g.fillText(i===4?'happy birthday my love 💍':'happy birthday! 🎂',PX+168,y+90);g.textAlign='right';g.fillStyle='#2481cc';F(38,700);g.fillText(d,PX+PW-44,y+40);F(40,500);g.fillText('🕛',PX+PW-44,y+92);g.restore()});g.restore()}
function world(t){TT=t;
  if(t<6.7){bgd('#38b0f0','#1c6fc4');rays(t);as('friend','Mom',()=>{potato(W/2,560,1,{a:0,f:0,j:1,lx:0,ly:.6},t);
      if(t<3.1)chat(true,t,()=>{field(true,'happy birthday mom! 🎂');popup(t,1.25,2.25,['🔕  Send without sound','📅  Schedule message'],PX+PW-30,PY+PH-140,640,[1,1.95]);
        const k=P(t,2.3,.18);if(k>0){g.fillStyle=`rgba(10,30,50,${.45*k})`;g.fillRect(PX,PY,PW,PH);g.save();g.translate(W/2,PY+500);g.scale(back(k),back(k));g.fillStyle='#fff';rr(-340,-190,680,380,40);g.fill();g.textAlign='center';g.textBaseline='middle';g.fillStyle='#111';F(64,800);g.fillText('Mar 3, 00:00',0,-85);g.fillStyle='#2481cc';rr(-280,30,560,110,26);g.fill();g.fillStyle='#fff';F(48,700);g.fillText('Schedule',0,86);g.restore()}
      },'last seen recently');else list(t)});
    if(t<2.2)title('How I NEVER forget','a birthday',1);if(t>=2.3)cap('SCHEDULE MESSAGE 📅',2.3,t,'#fff','#1c6fc4');
    if(t>5.6)title('One evening.','Zero effort.',P(t,5.6,.18));
    tapAt(t,[[.95,PX+PW-76,PY+PH-64],[1.75,PX+PW-330,PY+PH-198],[2.8,W/2,PY+586]])}
  else if(t<10.9){const s=[['boss','Boss','#ffb347','#e8701a','Nobody else did.','You are PROMOTED'],['gran','Grandma','#c77dff','#7b2cbf','you remembered!! 😭❤️','Here is $20']],i=t<8.8?0:1,q=s[i],t0=i?8.8:6.7;bgd(q[2],q[3]);rays(t);as(q[0],q[1],()=>{potato(W/2,560,1,{a:0,f:0,j:io(P(t,t0+.35,.3)),lx:0,ly:.6},t);chat(true,t,()=>{bubble('happy birthday! 🎂',true,PY+290,{k:P(t,t0+.12,.15),mine:'#e1ffc7'});bubble(q[4],false,PY+412,{k:P(t,t0+.65,.18)});bubble(q[5],false,PY+534,{k:P(t,t0+1.2,.18),c:'#fff3c4'})},'online')});cap(i?'AUG 21, 00:00 ✅':'JUN 12, 00:00 ✅',t0,t,'#fff',q[3]);confetti(t,i?10:7.9)}
  else if(t<12.3){g.fillStyle='#0a0a12';g.fillRect(0,0,W,H);const b=Math.floor((t-10.9)*2)%2===0;g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';F(230,900);g.fillText(t<11.9?(b?'23:59':'23 59'):'00:00',W/2,870);F(84,900);g.fillStyle='#ff5277';g.fillText('DEC 24',W/2,660)}
  else{const a=io(P(t,14.7,.25)),fly=back(P(t,14.6,.3));bgd(hx('#ff8fb8','#d32020',a),hx('#b03a78','#5c0d14',a));rays(t);
    as('ex','Emma (EX) 💀',()=>{potato(mix(W/2,340,eo(P(t,14.6,.3))),570,mix(1,.88,a),{a:0,f:0,j:0,w:1,lx:t>14.7?.8:0,ly:.4},t);
      if(t>14.6){KIND='bro';potato(1100-360*fly,545,1.05,{a:1,f:0,j:0,lx:-.1,ly:.3},t);KIND='ex'}
      chat(true,t,()=>{const y=PY+290;bubble('happy birthday my love ❤️\nwill you marry me? 💍',true,y+62,{k:P(t,12.45,.18),mine:'#e1ffc7'});
        if(t>12.9&&t<13.5)typing(y+184,t);bubble('we broke up in MAY',false,y+184,{k:P(t,13.5,.18)});bubble('this is her HUSBAND',false,y+306,{k:P(t,14.8,.18),c:'#ffd6d1'});bubble('nice ring. send your address',false,y+428,{k:P(t,16.1,.18),c:'#ffd6d1'})},t>12.9&&t<13.5?'typing…':'online')});
    if(t<14.55){}else title('You forgot','to cancel ONE',P(t,14.95,.18))}
}
window.draw=T=>film(T,{rw:[99,99.5,0],shake:[[2.95,8],[7.9,10],[10,12],[11.9,16],[12.45,24],[13.5,14],[14.65,36,.6],[16.1,20]],zoom:[12.45,14.7]});
