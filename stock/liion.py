from kit import *
LI,EL=hx('ffb02e'),hx('ffe95c');X0,X1,Y0,Y1=330,1590,440,980
AN=(400,830);CA=(1090,1520);SEP=960
R=np.random.default_rng(5);LY=[Y0+38+i*(Y1-Y0-76)/8 for i in range(9)]      # 9 layer planes, 8 galleries
GAL=[(LY[i]+LY[i+1])/2 for i in range(8)]
IONS=[]
for r in range(8):
    for k in range(6):IONS.append([AN[0]+52+k*70,GAL[r],CA[0]+48+k*66,GAL[r]])
o=np.array([(5-(i%6))*.55+R.uniform(0,2.2) for i in range(48)]);o=(o-o.min())/(o.max()-o.min())
o2=np.array([(i%6)*.55+R.uniform(0,2.6) for i in range(48)]);o2=(o2-o2.min())/(o2.max()-o2.min())
WOB=R.uniform(-1,1,(48,2))
def cyc(f): # 0..1 state of charge moved to the cathode; first half = discharge
    return (f*2,1) if f<.5 else (f*2-1,-1)
def pos(i,f):
    t,d=cyc(f);a=IONS[i]
    k=o[i] if d==1 else o2[i]
    u=sm((t-.05-k*.6)/.28)
    if d==-1:u=1-u
    ax,ay,cx,cy=a;x=ax+(cx-ax)*u;e=(x-AN[1])/(CA[0]-AN[1]);y=ay+(20*WOB[i,0]*math.sin(TAU*e) if 0<e<1 else 0)
    return x,y,0<u<1
wireD=resample(rnd([(365,440),(365,300),(1555,300),(1555,440)],40));wireC=resample(rnd([(365,440),(365,92),(1555,92),(1555,440)],40))
def octa(c,x,y,r):
    c.new_path();[c.line_to(x+r*math.cos(TAU*k/6),y+r*.62*math.sin(TAU*k/6)) for k in range(6)];c.close_path()
def paint(c):
    for w in(wireD,wireC):line(c,w[::6],14,'53688f')
    for w in(wireD,wireC):line(c,w[::6],8,'c98a4a')
    rr(c,X0-34,Y0-30,X1-X0+68,Y1-Y0+60,44);c.set_source(lin(0,Y0,0,Y1,(0,hx('dfe9f8')),(1,hx('53688f'))));c.fill()
    flat(c,X0-18,Y0-14,X1-X0+36,Y1-Y0+28,30,'0e2340')
    c.set_source(lin(AN[1],0,CA[0],0,(0,hx('2aa6b8'),.35),(.5,hx('2aa6b8'),.5),(1,hx('2aa6b8'),.35)));c.rectangle(AN[1],Y0,CA[0]-AN[1],Y1-Y0);c.fill()
    box(c,X0,Y0,70,Y1-Y0,10,'f0a36a','a4562a',True);box(c,CA[1],Y0,70,Y1-Y0,10,'f4f8ff','8fa1bd',True)
    flat(c,AN[0],Y0,AN[1]-AN[0],Y1-Y0,4,'172033');flat(c,CA[0],Y0,CA[1]-CA[0],Y1-Y0,4,'1c1f4a')
    for y in LY:                              # graphite sheets
        for k in range(18):
            x=AN[0]+14+k*24;yy=y+(4 if k%2 else -4);
            if k<17:line(c,[(x,yy),(x+24,y+(-4 if k%2 else 4))],5,'8a97ad')
            disc(c,x,yy,6.5,'c9d3e4')
        for k in range(9):                    # oxide slabs
            octa(c,CA[0]+26+k*47.5,y,25);c.set_source_rgb(*hx('5a5fd6'));c.fill_preserve();c.set_line_width(3);c.set_source_rgb(*hx('8f94ff'));c.stroke();disc(c,CA[0]+26+k*47.5,y,6,'d9dbff')
            for e in(-1,1):disc(c,CA[0]+26+k*47.5+e*23.7,y,5.5,'ff6b6b')
    # porous separator
    c.save();c.rectangle(SEP-24,Y0,48,Y1-Y0);c.clip();c.set_source_rgb(*hx('e8eef8'));c.paint()
    for g_ in GAL:flat(c,SEP-40,g_-18,80,36,14,'1f6f82')
    for y in LY:disc(c,SEP-11,y,6,'1f6f82');disc(c,SEP+11,y,6,'1f6f82')
    c.restore()
    box(c,325,418,80,26,6,'f0a36a','a4562a');box(c,1515,418,80,26,6,'f4f8ff','8fa1bd')
def draw(c,f):
    t,d=cyc(f);act=sm(t/.05)*sm((1-t)/.05);on=act if d==1 else 0;ch=act if d==-1 else 0
    P=[pos(i,f) for i in range(48)]
    for x,y,m in P:
        if m:glow(c,x,y,34,LI,.55)
        disc(c,x,y,15,LI);disc(c,x-4,y-5,5,'fff0c8');line(c,[(x-6,y+1),(x+6,y+1)],3.4,'7a3d00');line(c,[(x,y-5),(x,y+7)],3.4,'7a3d00')
    # electrons: circuit carries exactly as many as ions cross
    done=E[int(round(f*N))%N]
    w=wireD if d==1 else wireC;n=26
    for i in range(n):
        u=((i+done*1.0)/n)%1
        q=w[int(u*(len(w)-1))]
        if act>0:glow(c,*q,20,EL,.5*act);disc(c,*q,8,EL,act);line(c,[(q[0]-4,q[1]),(q[0]+4,q[1])],2.6,'7a5a00',act)
    # bulb on the discharge branch
    bulb(c,960,278,on)
    # charger on the upper branch
    if ch:glow(c,960,92,190,hx('4dff9a'),.55*ch)
    box(c,885,46,150,92,20,'dfe9f8','6d82aa');flat(c,897,58,126,68,12,mix(hx('16294b'),hx('0f5a3a'),ch))
    c.new_path();[c.line_to(960+a*.85,92+b*.85) for a,b in((8,-34),(-22,6),(-3,6),(-8,34),(22,-6),(3,-6))];c.close_path();c.set_source_rgb(*mix(hx('5d7096'),hx('7dffb4'),ch));c.fill()
    # charge gauge
    lv=sum((SEP-x)>0 and 1 or 0 for x,_,_ in P) if 0 else sum(1-min(1,max(0,(x-AN[1])/(CA[0]-AN[1]))) for x,_,_ in P)/48
    box(c,1700,560,120,300,20,'dfe9f8','6d82aa');box(c,1732,536,56,28,8,'dfe9f8','8fa1bd');flat(c,1714,574,92,272,12,DARK)
    h=260*max(.03,lv);flat(c,1720,580+260-h,80,h,8,mix(hx('ff5a4a'),hx('4dff9a'),sm(lv*1.4)))
E=[];q=0
for i in range(N):
    E.append(q);f=i/N;t,d=cyc(f);q+=d*sm(t/.08)*sm((1-t)/.08)*52/N*2
if __name__=='__main__':main('lithium-ion-battery',lambda s:bg(s,'132b3f','07121d',[(620,700,760,hx('ffb02e'),.12),(1300,700,760,hx('5a5fd6'),.24)],paint),draw)
