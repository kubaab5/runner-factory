// 3 AM: a normal text wakes your friend, a silent one does not
const DUR=19.6,MSG='bro look at this duck 🦆';
function room(n,w=n){ // n: 1 night, 0 day
  bgd(hx('#8fd3ff','#131a3d',n),hx('#ffe3a8','#2a2f6b',n));
  g.fillStyle=hx('#fff3d0','#0b1130',n);rr(690,110,300,330,24);g.fill();g.save();rr(704,124,272,302,14);g.clip();g.fillStyle=hx('#8fd8ff','#1d2a66',w);g.fillRect(704,124,272,302);
  g.fillStyle='#fff6c9';g.beginPath();g.arc(880,mix(560,220,w),52,0,7);g.fill();g.fillStyle=hx('#8fd8ff','#1d2a66',w);g.beginPath();g.arc(902,mix(560,206,w),46,0,7);g.fill();g.fillStyle='#ffd23b';g.beginPath();g.arc(790,mix(220,660,w),58,0,7);g.fill();
  g.fillStyle=`rgba(255,255,255,${w})`;for(const[x,y]of[[740,170],[790,300],[850,370],[930,330],[745,390]]){g.beginPath();g.arc(x,y,5,0,7);g.fill()}g.restore();g.fillStyle=hx('#fff3d0','#0b1130',n);g.fillRect(832,124,14,302);
  g.fillStyle=hx('#a8683c','#3a2538',n);rr(120,440,840,420,60);g.fill();g.fillStyle=hx('#ffffff','#a9b4e6',n);rr(230,480,620,260,110);g.fill()}
function bed(n){g.fillStyle=hx('#ff7a59','#5a3a8c',n);g.beginPath();g.moveTo(100,900);g.lineTo(100,740);g.bezierCurveTo(300,690,430,745,540,725);g.bezierCurveTo(700,700,820,745,980,720);g.lineTo(980,900);g.fill();g.fillStyle='rgba(255,255,255,.18)';g.beginPath();g.moveTo(100,740);g.bezierCurveTo(300,690,430,745,540,725);g.bezierCurveTo(700,700,820,745,980,720);g.lineTo(980,752);g.bezierCurveTo(820,777,700,732,540,757);g.bezierCurveTo(430,777,300,722,100,772);g.fill()}
function zz(t){g.textAlign='center';g.textBaseline='middle';for(let i=0;i<3;i++){const q=(t*.45+i/3)%1;g.save();g.globalAlpha=Math.sin(q*Math.PI);g.translate(300-q*90,430-q*230);g.rotate(-.2+q*.3);F(56+q*52,900);g.fillStyle='#fff';g.fillText('Z',0,0);g.restore()}}
function field(tg,txt,t){g.fillStyle='#fff';g.fillRect(PX,PY+PH-128,PW,128);g.textAlign='left';g.textBaseline='middle';F(42,500);g.fillStyle=txt?'#222':'#a3acb5';g.fillText(txt||'Message',PX+44,PY+PH-62);g.fillStyle=tg?'#2481cc':'#4d5a57';g.beginPath();g.arc(PX+PW-76,PY+PH-64,46,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.moveTo(PX+PW-98,PY+PH-90);g.lineTo(PX+PW-48,PY+PH-64);g.lineTo(PX+PW-98,PY+PH-38);g.lineTo(PX+PW-88,PY+PH-64);g.fill()}
function world(t){
  const tg=t>=8.7,wake=!tg&&t>=1.7;
  const n=tg?1-io(P(t,12.2,1.1)):1;const morning=tg&&t>=12.9;
  const lamp=wake?1:0;room(n*(wake?.45:1),n);if(wake&&t<1.9){g.fillStyle='rgba(255,255,220,.6)';g.fillRect(0,0,W,H)}
  const m={a:wake?io(P(t,3.6,.3)):0,f:0,j:morning?1:0,lx:0,ly:.5,sl:!(wake||morning)};if(wake&&t<3.5){m.w=1;m.lx=Math.sin(t*22)*.3;m.ly=0}
  const jump=wake?-90*Math.sin(P(t,1.7,.5)*Math.PI):0;
  g.save();if(m.sl){g.translate(540,600);g.rotate(-.07);g.translate(-540,-600)}potato(540,590+jump,.92,m,t);g.restore();bed(n*(wake?.45:1));if(m.sl&&t>=1.6)zz(t);
  if(wake&&t<3.2){g.save();g.translate(250,520);g.rotate(-.2);const k=back(P(t,1.7,.2));g.scale(k,k);F(120,900);g.lineWidth=22;g.strokeStyle='#14181f';g.lineJoin='round';g.textAlign='center';g.strokeText('DING!',0,0);g.fillStyle='#ffd23b';g.fillText('DING!',0,0);g.restore()}
  if(!tg)chat(false,t,()=>{let y=PY+290;bubble(MSG,true,y,{k:P(t,1.55,.15),mine:'#c9efc0'});y+=122;
    if(t>2.7&&t<3.5)typing(y,t);bubble('WHO DIED???',false,y,{k:P(t,3.5,.18)});y+=122;bubble('it is 3 AM',false,y,{k:P(t,4.6,.18)});y+=122;bubble('A DUCK?!',false,y,{k:P(t,5.6,.18)});
    y+=112;const k=P(t,6.6,.2);if(k>0){F(38,700);g.save();g.globalAlpha=k;g.fillStyle='#c62828';rr(W/2-255,y-78,510,78,39);g.fill();g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';g.fillText('You have been blocked',W/2,y-38);g.restore()}
    field(false,t<1.55?MSG:'',t)},t>2.7&&t<3.5?'typing…':'last seen at 11 PM');
  else chat(true,t,()=>{const sent=t>=10.6;let y=PY+290;bubble(MSG,true,y,{k:P(t,10.6,.2),mine:'#e1ffc7'});y+=122;
    if(t>13.4&&t<14.1)typing(y,t);bubble('good morning! best duck ever ❤️',false,y,{k:P(t,14.1,.18)});
    ['🦆🦆🦆🦆🦆','here are my 47 ducks','🦆🦆🦆🦆🦆🦆🦆'].forEach((s,i)=>{y+=109;bubble(s,false,y,{k:P(t,16.6+i*.45,.15)})});
    field(true,sent?'':MSG,t);popup(t,9.55,10.55,['🔕  Send without sound','🗓  Schedule message'],PX+PW-30,PY+PH-140,640,[0,10.3])},t>13.4&&t<14.1?'typing…':morning?'online':'last seen at 11 PM');
  if(t<1.6)title("It's 3 AM. You",'found a duck.',1);
  if(t>16.5){title('He did NOT','send it silently',P(t,16.5,.2))}
  if(!tg)cap('NORMAL TEXT',2.1,t,'#14181f','#fff');else if(t<10.7){cap('TELEGRAM',8.8,t,'#fff','#1c6fc4')}else if(t<16.4)cap('SEND WITHOUT SOUND 🔕',10.7,t,'#fff','#1c6fc4');
  tapAt(t,[[1.35,PX+PW-76,PY+PH-64],[9.3,PX+PW-76,PY+PH-64],[10.25,PX+PW-330,PY+PH-314]])}
window.draw=T=>film(T,{rw:[7.7,8.7,.4],shake:[[1.7,40,.6],[3.5,18],[5.6,20],[6.6,26],[16.6,14],[17.05,18],[17.5,24]],zoom:[1.7,16.6]});
