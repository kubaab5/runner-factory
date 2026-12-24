from kit import *
HP,EL,OX,HY=hx('ffb02e'),hx('ffe95c'),hx('ff5a55'),hx('e9f2ff')
T,B_=400,960; XA,XM,XC=700,960,1220     # gas channels / catalyst faces
CA,CC=842,1078; M=16; ROW=[T+66+((k*5)%M)*29 for k in range(M)]
L_=resample(rnd([(842,470),(790,470),(790,250),(790,170),(1130,170),(1130,470),(1078,470)],50))
R=np.random.default_rng(8);W1=R.uniform(-1,1,(M,8))
def along(p,u):
    i=min(1,max(0,u))*(len(p)-1);j=int(i);q=p[j]+(p[min(j+1,len(p)-1)]-p[j])*(i-j);return float(q[0]),float(q[1])
def h2(c,x,y,a=0,sp=9):
    for s in(-1,1):atom(c,x+s*sp*math.cos(a),y+s*sp*math.sin(a),11,HY)
def atom(c,x,y,r,k):
    disc(c,x,y,r,tuple(v*.62 for v in k));disc(c,x,y,r-1.8,k);disc(c,x-r*.3,y-r*.32,r*.28,mix(k,(1,1,1),.75))
def water(c,x,y,a,k=1):
    glow(c,x,y,38,hx('4aa8ff'),.5)
    for s in(-.9,.9):atom(c,x+17*k*math.cos(a+s),y+17*k*math.sin(a+s),9.5,HY)
    atom(c,x,y,15,OX)
def paint(c):
    line(c,[(790,T+10),(790,215),(790+45,170),(1130-45,170),(1130,215),(1130,T+10)],16,'53688f');line(c,[(790,T+10),(790,215),(835,170),(1085,170),(1130,215),(1130,T+10)],9,'c98a4a')
    box(c,560,T-26,800,B_-T+52,30,'dfe9f8','53688f');flat(c,578,T-8,764,B_-T+16,18,'0c1c38')
    # channels
    for x,k in((590,hx('5fb8ff')),(1160,hx('ff7a75'))):
        c.set_source(lin(x,0,x+170,0,(0,k,.20),(1,k,.10)));c.rectangle(x,T,170,B_-T);c.fill()
    # porous electrodes
    g=np.random.default_rng(4)
    for x0,x1,k in((760,CA-14,'3d4a63'),(CC+14,1160,'3d4a63')):
        c.rectangle(x0,T,x1-x0,B_-T);c.set_source_rgb(*hx('202b42'));c.fill()
        c.save();c.rectangle(x0,T,x1-x0,B_-T);c.clip()
        for _ in range(150):
            x,y,a=g.uniform(x0,x1),g.uniform(T,B_),g.uniform(0,TAU);line(c,[(x-26*math.cos(a),y-26*math.sin(a)),(x+26*math.cos(a),y+26*math.sin(a))],4.5,mix(hx('4a5873'),hx('8593b0'),g.uniform()),.75)
        c.restore()
    for x in(CA,CC):                      # catalyst
        c.rectangle(x-14,T,28,B_-T);c.set_source_rgb(*hx('12203c'));c.fill()
        for i in range(27):
            for j in(-1,0,1):disc(c,x+j*9,T+11+i*20.8+(10 if j else 0),5.6,'ffd98a' if (i+j)%3 else 'fff1c9')
    c.set_source(lin(CA+14,0,CC-14,0,(0,hx('7a6bff'),.55),(.5,hx('9c90ff'),.75),(1,hx('7a6bff'),.55)));c.rectangle(CA+14,T,CC-CA-28,B_-T);c.fill()
    for i in range(12):
        y=T+24+i*46;c.new_path();c.move_to(CA+20,y);
        for q in range(9):
            x=CA+20+q*24;c.curve_to(x+8,y-9,x+16,y+9,x+24,y) if x+24<CC-14 else None
        c.set_line_width(3);c.set_source_rgba(1,1,1,.22);c.stroke()
    # inlets, outlet
    for x0,x1,y in((250,600,T+60),(1320,1670,T+60),(1320,1670,B_-60)):
        c.rectangle(x0,y-34,x1-x0,68);c.set_source(lin(0,y-34,0,y+34,(0,hx('dfe9f8')),(1,hx('6d82aa'))));c.fill();c.rectangle(x0,y-24,x1-x0,48);c.set_source_rgb(*hx('0c1c38'));c.fill()
    for x,y,k in((150,T+60,'4a9fe8'),(1770,T+60,'e8635e')):
        box(c,x-100,y-130,200,300,60,k,'1d3358' if k[0]=='4' else '5a1f2a');box(c,x-32,y-158,64,34,10,'dfe9f8','6d82aa')
    h2(c,150,T+80,0,17) ;disc(c,150-17,T+80,20,'e9f2ff');disc(c,150+17,T+80,20,'d5e4fb')
    disc(c,1770-20,T+80,24,'ff8a85');disc(c,1770+20,T+80,24,'ff6f69')
    # drop
    c.new_path();x,y=1770,B_-60;c.move_to(x,y-62);c.curve_to(x+16,y-30,x+44,y-8,x+44,y+18);c.arc(x,y+18,44,0,TAU/2);c.curve_to(x-44,y-8,x-16,y-30,x,y-62);c.set_source(lin(0,y-62,0,y+62,(0,hx('9fd4ff')),(1,hx('2f7fe0'))));c.fill()
def draw(c,f):
    glow(c,960,170,250,hx('ffd75a'),.0)
    for k in range(M):
        u=(f*2+k/M)%1;y=ROW[k];a0=k*1.3+u*9
        if u<.30:                                  # hydrogen arrives and touches the catalyst
            for s in(-1,1):
                p=PH[k][0 if s<0 else 1];x,yy=along(p,sm(u/.30));h2(c,x,yy,a0*s)
        elif u<.36:
            q=(u-.30)/.06
            for s in(-1,1):glow(c,CA-4,y+s*15,46,HP,.8*math.sin(q*TAU/2));h2(c,CA-4,y+s*15,TAU/4,9+5*q)
        if .33<u<.72:                              # protons through the membrane
            for s in range(4):
                q=sm((u-.36-.012*((s*2+k)%4))/.27)
                x=CA+6+(CC-CA-12)*q;yy=y+(s-1.5)*17+13*W1[k,s]*math.sin(q*TAU*1.5)*math.sin(q*TAU/2)
                if u>.36:glow(c,x,yy,30,HP,.6);disc(c,x,yy,10.5,HP);line(c,[(x-5,yy),(x+5,yy)],3,'7a3d00');line(c,[(x,yy-5),(x,yy+5)],3,'7a3d00')
            if u>.36:                              # electrons take the outer circuit
                for s in range(4):
                    v=(u-.36)/.32-s*.045
                    if 0<v<1:
                        x,yy=along(PE[k],v);glow(c,x,yy,22,EL,.55);disc(c,x,yy,9,EL);line(c,[(x-4.6,yy),(x+4.6,yy)],2.8,'7a5a00')
        if .30<u<.68:                              # oxygen
            x,yy=along(PO[k],sm((u-.30)/.36));
            for s in(-1,1):atom(c,x+s*11*math.cos(a0),yy+s*11*math.sin(a0),15,OX)
        elif .68<=u:
            q=(u-.68)/.06
            if q<1:glow(c,CC+4,y,80,hx('6fc0ff'),.9*math.sin(q*TAU/2))
            for s in(0,1):
                x,yy=along(PW[k][s],sm((u-.70-s*.025)/.275));water(c,x,yy,a0*.6+s*2,1)
    # electric load
    p=.92+.08*math.sin(f*TAU*20);bulb(c,960,176,p)
    disc(c,960,170,0.1,EL)
def P_(*q):return resample(rnd(list(q),30))
PH=[[P_((270,T+60+s*9),(640+s*26+(k%3)*18,T+60+s*9),(640+s*26+(k%3)*18,ROW[k]+s*15+ (24 if ROW[k]<T+90 else 0)),(CA-4,ROW[k]+s*15)) for s in(-1,1)] for k in range(M)]
PO=[P_((1655,T+60),(1235-(k%3)*18,T+60),(1235-(k%3)*18,ROW[k]+(24 if ROW[k]<T+90 else 0)),(CC+6,ROW[k])) for k in range(M)]
PW=[[P_((CC+10,ROW[k]+s*16),(1275+s*22,ROW[k]+s*16),(1275+s*22,B_-60+s*10-5),(1662,B_-60+s*10-5)) for s in(0,1)] for k in range(M)]
PE=[P_((CA-6,ROW[k]),(790,ROW[k]),(790,170),(1130,170),(1130,ROW[k]),(CC+6,ROW[k])) for k in range(M)]
if __name__=='__main__':main('hydrogen-fuel-cell',lambda s:bg(s,'12304a','07131f',[(330,520,640,hx('4a9fe8'),.22),(1600,560,640,hx('e8635e'),.16)],paint),draw)
