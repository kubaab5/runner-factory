from e import *
from k import dia
from m import heart
import sys
_ad=S.add
def _add(s,g,fill,clip=True,op=None):_ad(s,g.simplify(.35),fill,clip,op)
S.add=_add
C=math.cos;N_=math.sin;rad=math.radians
seg=lambda w,*p:LineString(p).buffer(w/2,16,join_style=1)
pol=lambda *p:Polygon(p)
def pt(x,y,r,a):return (x+r*C(rad(a)),y+r*N_(rad(a)))
def wedge(x,y,r0,r1,a0,a1,n=120):
    t=np.linspace(a0,a1,n);return Polygon([pt(x,y,r1,a) for a in t]+[pt(x,y,r0,a) for a in t[::-1]])
def arcb(x,y,r,a0,a1,w,cap=1):return LineString([pt(x,y,r,a) for a in np.linspace(a0,a1,90)]).buffer(w/2,16,cap_style=cap)
def leaf(x,y,l,w,rot):
    a=bez((0,0),(l*.25,-w),(l*.75,-w*.8),(l,0));b=[(p,-q) for p,q in a[::-1]];return at(A.rotate(Polygon(a+b),rot,origin=(0,0)),x,y)
def signs():
    W,H=6000,4700;s=S(W,H,'#ffffff');Bd=Font(fp('Inter-SemiBold.*'));Y,K='#ffc800','#17181c'
    c=lambda x,y,r:circle(x,y,r)
    bolt=pol((38,-190),(-78,28),(-8,28),(-46,170),(84,-42),(12,-42),(66,-190))
    flame=Polygon(bez((0,150),(-150,150),(-130,-10),(-50,-70))+bez((-50,-70),(-45,-20),(-20,-10),(-8,-20))+bez((-8,-20),(-40,-110),(10,-160),(50,-195))+bez((50,-195),(35,-110),(150,-50),(120,60))+bez((120,60),(110,130),(60,150),(0,150))).buffer(0).difference(Polygon(bez((5,150),(-65,150),(-60,70),(5,10))+bez((5,10),(5,60),(75,70),(60,115))+bez((60,115),(50,145),(30,150),(5,150))).buffer(0))
    tref=U([wedge(0,0,48,170,a,a+60) for a in(60,180,300)]+[c(0,0,30)])
    skull=U([A.scale(c(0,-70,105),1,.95),rr(-58,-10,58,62,14)]).difference(U([c(-42,-62,29),c(42,-62,29),pol((0,-32),(-15,2),(15,2)),B(-23,26,-15,64),B(15,26,23,64)]))
    bone=lambda a:A.rotate(U([seg(30,(-140,0),(140,0))]+[c(sx*146,sy*19,24) for sx in(1,-1) for sy in(1,-1)]),a,origin=(0,0))
    skull=U([skull,at(U([bone(18),bone(-18)]),0,118).difference(skull.buffer(12))])
    flake=U([A.rotate(U([seg(20,(0,0),(0,-165)),seg(16,(0,-105),(-42,-147)),seg(16,(0,-105),(42,-147)),seg(16,(0,-60),(-32,-92)),seg(16,(0,-60),(32,-92))]),60*k,origin=(0,0)) for k in range(6)])
    hot=U([U([Polygon(np.r_[[(x+26*N_(t*T)-11,60-190*t) for t in np.linspace(0,1,50)],[(x+26*N_(t*T)+11,60-190*t) for t in np.linspace(1,0,50)]]) for x in(-90,0,90)]),rr(-150,95,150,128,16)])
    magnet=at(U([wedge(0,0,58,130,0,180),B(-130,-95,-58,2),B(58,-95,130,2)]).difference(U([B(-140,-52,-50,-38),B(50,-52,140,-38)])),0,20);magnet=U([magnet,seg(13,(-94,-180),(-94,-112)),seg(13,(94,-180),(94,-112))]) 
    laser=U([c(-70,30,34)]+[seg(13,pt(-70,30,52,a),pt(-70,30,120 if a%30 else 105,a)) for a in range(30,360,30)]+[seg(18,(-70,30),(175,30))])
    man=lambda:0
    slip=U([c(-104,-128,36),seg(50,(-76,-74),(-4,18)),seg(28,(-78,-72),(-18,-104),(34,-140)),seg(28,(-80,-70),(-142,-28),(-150,40)),seg(34,(-4,18),(74,-14),(146,-58)),seg(34,(-4,18),(46,66),(118,96)),seg(16,(-20,118),(20,104),(60,118)),seg(20,(-150,152),(150,152))])
    trip=U([c(62,-140,36),seg(50,(36,-84),(-22,4)),seg(28,(38,-80),(104,-52),(150,-86)),seg(28,(30,-82),(-52,-92),(-88,-40)),seg(34,(-22,4),(52,38),(58,102)),seg(34,(-22,4),(-88,50),(-142,34)),rr(84,96,150,152,4),seg(20,(-150,152),(150,152))])
    boom=U([nstar(0,-10,170,11,.52)]).difference(nstar(0,-10,92,9,.55))
    cor=U([rr(-150,110,30,140,4),seg(26,(-150,-120),(-80,-60)),A.rotate(rr(-190,-150,-90,-112,8),40,origin=(-140,-130)),c(-62,-22,14),c(-50,28,16),c(-56,74,12)]) 
    gas=U([rr(-62,-70,62,150,34),rr(-26,-112,26,-60,8),rr(-52,-142,52,-118,10),seg(14,(40,-130),(84,-130))]).difference(B(-62,0,62,22))
    noise=U([pol((-150,-42),(-88,-42),(-10,-118),(-10,118),(-88,42),(-150,42)).buffer(8)]+[arcb(-10,0,r,-42,42,20) for r in(66,112,158)])
    fork=U([rr(-150,-20,10,86,14),pol((-120,-20),(-96,-128),(-10,-128),(10,-20),(-14,-20),(-28,-106),(-82,-106),(-98,-20)),rr(28,-150,50,110,3),rr(28,88,160,110,3),rr(64,10,150,80,3),c(-104,100,36),c(-14,100,36)]).difference(U([c(-104,100,14),c(-14,100,14)]))
    ex=U([rr(-24,-165,24,55,22),c(0,118,30)])
    L=[('General warning',ex),('High voltage',bolt),('Flammable',flame),('Radioactive',tref),('Toxic',skull),('Low temperature',flake),('Hot surface',hot),('Magnetic field',magnet),('Laser beam',laser),('Slippery floor',slip),('Trip hazard',trip),('Explosive',boom),('Pressurized gas',gas),('Loud noise',noise),('Forklift traffic',fork)]
    for i,(n,g) in enumerate(L):
        x,y=700+(i%5)*1150,720+(i//5)*1500;s.group(n.lower().replace(' ','-'));t=lambda r:Polygon([(0,-r),(r*.866,r*.5),(-r*.866,r*.5)])
        s.add(at(t(560).buffer(46,32),x,y),K);s.add(at(t(505).buffer(38,32),x,y),Y)
        b=g.bounds;k=min(500/(b[2]-b[0]),470/(b[3]-b[1]));g=at(g,-(b[0]+b[2])/2,-(b[1]+b[3])/2);s.add(at(A.scale(g,k,k,origin=(0,0)),x,y+45),K);Bd.put(s,n,x,y+520,104,K);s.end()
    s.save('hazard-warning-signs-set.svg')
def weather():
    W,H=6000,4500;s=S(W,H,'#eaf3fb');Bd=Font(fp('Poppins-Medium.*'))
    def cloud(k=1,dy=0):return A.scale(U([circle(-95,20,72),circle(-10,-45,105),circle(100,10,80),rr(-165,15,180,92,38)]),k,k,origin=(0,0))
    sg=lambda:s.grad
    def sun(x,y,r,rays=True):
        if rays:
            for a in range(0,360,45):s.add(A.rotate(rr(x-r*.09,y-r*1.62,x+r*.09,y-r*1.22,r*.09),a,origin=(x,y)),'#ffb020')
        s.add(circle(x,y,r),s.grad('linear',[(0,'#ffd84d'),(1,'#ff9f1c')],x1=x,y1=y-r,x2=x,y2=y+r))
    def moon(x,y,r):s.add(A.rotate(circle(x,y,r).difference(circle(x+r*.48,y-r*.28,r*.86)),0),s.grad('linear',[(0,'#ffe9a3'),(1,'#f6c244')],x1=x,y1=y-r,x2=x,y2=y+r))
    def cl(x,y,k=1.7,dark=0):s.add(at(cloud(k),x,y),s.grad('linear',[(0,'#ffffff'),(1,'#cfe0f2')] if not dark else [(0,'#8fa3bd'),(1,'#5b6f8c')],x1=x,y1=y-150*k,x2=x,y2=y+92*k))
    drop=lambda x,y,l:A.rotate(Polygon(bez((0,-l),(l*.1,-l*.5),(l*.42,-l*.2),(l*.42,l*.12))+bez((l*.42,l*.12),(l*.42,l*.68),(-l*.42,l*.68),(-l*.42,l*.12))+bez((-l*.42,l*.12),(-l*.42,-l*.2),(-l*.1,-l*.5),(0,-l))).buffer(0),14,origin=(0,0))
    def rain(x,y,n,l=74):
        for i in range(n):s.add(at(drop(0,0,l),x-190+i*380/(n-1 or 1),y+(46 if i%2 else 0)),'#2f8df0')
    fl=lambda r:U([A.rotate(U([seg(r*.16,(0,-r),(0,r)),seg(r*.13,(0,-r*.55),(-r*.3,-r*.88)),seg(r*.13,(0,-r*.55),(r*.3,-r*.88)),seg(r*.13,(0,r*.55),(-r*.3,r*.88)),seg(r*.13,(0,r*.55),(r*.3,r*.88))]),60*k,origin=(0,0)) for k in range(3)])
    bolt=pol((30,-150),(-88,40),(-10,40),(-44,170),(96,-32),(14,-32),(60,-150))
    def wind(x,y,c='#5f8fc4'):
        for yy,l,r,u in((-95,190,78,-1),(5,300,96,-1),(105,150,70,1)):
            p=[(x-300,y+yy),(x+l-60,y+yy)]+[(x+l-60+r*C(a),y+yy+u*r+r*N_(a)*1) for a in (np.linspace(T/4,-T*.42,50) if u<0 else np.linspace(-T/4,T*.42,50))];s.add(LineString(p).buffer(21,16),c)
    def d(n,x,y):
        if n=='Sunny':sun(x,y,185)
        if n=='Clear night':moon(x-10,y,225);[s.add(nstar(x+a,y+b,q,4,.38),'#f6c244') for a,b,q in((150,-130,58),(215,20,38))]
        if n=='Partly cloudy':sun(x+130,y-110,135);cl(x-20,y+60,1.5)
        if n=='Cloudy night':moon(x+130,y-165,170);cl(x-40,y+90,1.35)
        if n=='Cloudy':cl(x+120,y-90,1.15,1);cl(x-30,y+45,1.65)
        if n=='Overcast':cl(x,y,1.75,1)
        if n=='Light rain':cl(x,y-80,1.55);rain(x,y+190,3)
        if n=='Heavy rain':cl(x,y-110,1.5,1);rain(x,y+110,5,66);rain(x+20,y+228,4,56)
        if n=='Sun shower':sun(x+140,y-170,120);cl(x-20,y-40,1.45);rain(x-10,y+210,4,66)
        if n=='Thunderstorm':cl(x,y-90,1.65,1);s.add(at(bolt,x+5,y+180),'#ffc22e')
        if n=='Storm with rain':cl(x,y-90,1.65,1);s.add(at(bolt,x+5,y+190),'#ffc22e');[s.add(at(drop(0,0,70),x+q,y+170),'#2f8df0') for q in(-190,-110,140,215)]
        if n=='Snow':cl(x,y-90,1.6);[s.add(at(fl(66),x+a,y+b),'#4aa6ea') for a,b in((-175,170),(0,235),(175,170))]
        if n=='Freezing':s.add(at(fl(225),x,y),'#3a9ae6')
        if n=='Hail':cl(x,y-90,1.6,1);[s.add(circle(x+a,y+b,q),'#8fc6ee') for a,b,q in((-180,150,34),(-90,235,40),(0,155,38),(90,240,34),(180,155,40),(-150,300,24),(150,310,26))]
        if n=='Windy':wind(x,y)
        if n=='Fog':cl(x,y-110,1.5);[s.add(rr(x-a,y+b,x+c,y+b+38,19),'#8ea9c6') for a,b,c in((270,70,200),(210,145,270),(260,220,150))]
        if n=='Tornado':[s.add(rr(x+o-w,y-230+i*76,x+o+w,y-184+i*76,23),'#5b6f8c') for i,(w,o) in enumerate(((250,0),(200,25),(150,40),(105,25),(66,0),(34,-26),(20,-40)))]
        if n=='Hot':
            q=U([rr(x-52,y-250,x+52,y+120,52),circle(x,y+150,102)]);s.add(q,'#ffffff');s.add(U([rr(x-22,y-150,x+22,y+120,22),circle(x,y+150,70)]),'#f0413c');s.add(q.buffer(16).difference(q),'#33475f');[s.add(rr(x+92,y-190+i*70,x+92+(80 if i%2==0 else 50),y-172+i*70,9),'#33475f') for i in range(4)]
        if n=='Humidity':s.add(A.translate(A.scale(A.rotate(drop(0,0,230),-14,origin=(0,0)),1.1,1.0,origin=(0,0)),x,y+30),s.grad('linear',[(0,'#6cc0ff'),(1,'#1f78dc')],x1=x,y1=y-200,x2=x,y2=y+190));s.add(arcb(x,y+72,70,95,160,20),'#ffffff')
        if n=='Rainbow':[s.add(wedge(x,y+150,300-(i+1)*36,300-i*36,180,360),c) for i,c in enumerate(('#ef4444','#f59e0b','#facc15','#22c55e','#3b82f6'))];cl(x-215,y+130,.75);cl(x+215,y+130,.75)
    L=['Sunny','Partly cloudy','Cloudy','Overcast','Light rain','Heavy rain','Sun shower','Thunderstorm','Storm with rain','Hail','Snow','Freezing','Fog','Windy','Tornado','Hot','Humidity','Rainbow','Clear night','Cloudy night']
    for i,n in enumerate(L):
        x,y=700+(i%5)*1150,560+(i//5)*1080;s.group(n.lower().replace(' ','-'));s.add(rr(x-500,y-450,x+500,y+530,90),'#ffffff');s.add(rr(x-470,y-420,x+470,y+330,70),'#dcebf8' if 'night' not in n else '#263a63');d(n,x,y-40);Bd.put(s,n,x,y+458,92,'#23354d');s.end()
    s.save('weather-forecast-icons-set.svg')
def circuit():
    W,H=6000,3400;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('radial',[(0,'#0f3b57'),(1,'#061420')],cx=W/2,cy=H/2,r=3300)+'"/>');random.seed(4);g=85;nx,ny=W//g+1,H//g+1;occ=set();cx,cy=nx//2,ny//2
    for i in range(cx-6,cx+7):
        for j in range(cy-6,cy+7):occ.add((i,j))
    D=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)];tr=[]
    def walk(x,y,d,m):
        p=[(x,y)];occ.add((x,y));run=0
        for _ in range(m):
            o=[d] if run<3 or random.random()<.84 else [(d+random.choice((-1,1)))%8,d]
            for q in o+[(d+1)%8,(d-1)%8]:
                a,b=x+D[q][0],y+D[q][1]
                if (a,b) in occ or not(-1<=a<=nx and -1<=b<=ny):continue
                if D[q][0] and D[q][1] and (a,y) in occ and (x,b) in occ:continue
                run=0 if q!=d else run+1;d=q;x,y=a,b;occ.add((x,y));p.append((x,y));break
            else:break
        return p
    st=[(cx-6+k,cy-7,6) for k in range(1,12)]+[(cx-6+k,cy+7,2) for k in range(1,12)]+[(cx-7,cy-6+k,4) for k in range(1,12)]+[(cx+7,cy-6+k,0) for k in range(1,12)];random.shuffle(st);tr=[walk(*q,random.randint(12,38)) for q in st]
    for _ in range(420):
        x,y=random.randrange(nx),random.randrange(ny)
        if (x,y) not in occ:tr.append(walk(x,y,random.choice((0,0,4,4,2,6,1,5)),random.randint(5,22)))
    tr=[t for t in tr if len(t)>3];ln=[];pad=[];ho=[];gl=[]
    for k,t in enumerate(tr):
        P=[(a*g,b*g) for a,b in t];(gl if k%5==0 else ln).append(LineString(P).buffer(9,8,join_style=1));e=[P[-1]]+([P[0]] if k>=44 else [])
        for q in e:pad.append((circle(*q,29).difference(circle(*q,14)),k%5==0));ho.append(circle(*q,14))
    s.group('traces');s.add(U(ln).difference(U(ho)),'#1c86a8');s.end();s.group('active-traces');s.add(U(gl).difference(U(ho)),'#42e8f5');s.end();s.group('pads');s.add(U([p for p,q in pad if not q]),'#2aa9cc');s.add(U([p for p,q in pad if q]),'#a8fbff');s.end()
    X,Y=cx*g,cy*g;s.group('processor');z=6*g+20
    for k in range(1,12):
        o=(k-6)*g
        for q in(B(X+o-17,Y-z-52,X+o+17,Y-z+40),B(X+o-17,Y+z-40,X+o+17,Y+z+52),B(X-z-52,Y+o-17,X-z+40,Y+o+17),B(X+z-40,Y+o-17,X+z+52,Y+o+17)):s.add(q,'#d9b45a')
    s.add(rr(X-z,Y-z,X+z,Y+z,46),'#0b1c2b');s.add(rr(X-z,Y-z,X+z,Y+z,46).difference(rr(X-z+13,Y-z+13,X+z-13,Y+z-13,36)),'#42e8f5');s.add(rr(X-370,Y-370,X+370,Y+370,30),s.grad('linear',[(0,'#17435c'),(1,'#0d2839')],x1=X-370,y1=Y-370,x2=X+370,y2=Y+370));s.add(circle(X-410,Y-410,24),'#42e8f5')
    Font(fp('Poppins-Bold.*')).put(s,'CPU',X,Y+88,250,'#a8fbff','m',14);s.end();s.save('circuit-board-processor-background.svg')
def gauges():
    W,H=6000,4300;s=S(W,H,'#ffffff');Bd,Rg=Font(fp('Inter-Bold.*')),Font(fp('Inter-SemiBold.*'));K='#1d2838';col=['#e5383b','#f77f2e','#fcbf2d','#a3c93a','#2f9e58'];nm=['VERY LOW','LOW','MEDIUM','HIGH','VERY HIGH']
    for i in range(5):
        x,y=700+i*1150,900;s.group('gauge-level-'+str(i+1))
        for k in range(5):s.add(wedge(x,y,300,470,180+k*36+1.1,216+k*36-1.1),col[k] if k<=i else '#dfe4ea')
        a=180+36*i+18;s.add(U([Polygon([pt(x,y,350,a),pt(x,y,34,a+90),pt(x,y,34,a-90)]),circle(x,y,46)]),K);s.add(circle(x,y,18),'#ffffff');Bd.put(s,nm[i],x,y+230,112,col[i]);s.end()
    for i in range(5):
        x,y=700+i*1150,2130;s.group('needle-dial-'+str(i+1))
        for k in range(60):
            t=k/59;j=t*4;m=min(int(j),3);f=j-m;c='#%02x%02x%02x'%tuple(round(int(col[m][q:q+2],16)*(1-f)+int(col[m+1][q:q+2],16)*f) for q in(1,3,5));s.add(wedge(x,y,390,470,150+k*4,154.15+k*4,6),c)
        for k in range(11):a=150+24*k;s.add(LineString([pt(x,y,365,a),pt(x,y,325 if k%5 else 300,a)]).buffer(7 if k%5 else 11),K)
        a=150+240*(i+.0)/4;s.add(Polygon([pt(x,y,330,a),pt(x,y,24,a+90),pt(x,y,60,a+180),pt(x,y,24,a-90)]),'#e5383b');s.add(circle(x,y,54),K);s.add(circle(x,y,20),'#ffffff');Bd.put(s,f'{i*25}%',x,y+340,150,K);s.end()
    for i in range(3):
        y=2900+i*430;x0,x1=260,5740;s.group('level-bar-'+str(i+1));n=5
        if i==0:
            for k in range(5):
                a=x0+(x1-x0)*k/5;q=B(a+8,y-60,x0+(x1-x0)*(k+1)/5-8,y+60);q=q.intersection(rr(x0,y-60,x1,y+60,60));s.add(q,col[k]);Rg.put(s,nm[k],(a*2+(x1-x0)/5)/2,y+24,70,'#ffffff' if k in(0,1,4) else K)
            px=x0+(x1-x0)*.7
        elif i==1:
            s.add(rr(x0,y-34,x1,y+34,34),s.grad('linear',[(k/4,c) for k,c in enumerate(col)],x1=x0,y1=0,x2=x1,y2=0));px=x0+(x1-x0)*.42
        else:
            for k in range(20):
                a=x0+(x1-x0)*k/20;s.add(rr(a+12,y-60,a+(x1-x0)/20-12,y+60,20),col[min(k//4,4)] if k<13 else '#dfe4ea')
            px=x0+(x1-x0)*.65
        s.add(U([circle(px,y-150,48),pol((px-40,y-125),(px+40,y-125),(px,y-72))]),K);s.add(circle(px,y-150,20),'#ffffff');s.end()
    s.save('gauge-level-indicators-set.svg')
def laurels():
    W,H=6000,4400;s=S(W,H,'#101a2c');Bd=Font(fp('Poppins-Bold.*'));Rg=Font(fp('Poppins-Medium.*'));t_=[['BEST','CHOICE','2027'],['No 1','IN SERVICE','AWARD'],['TOP','RATED','PRODUCT'],['25','YEARS','EXPERIENCE'],['100%','QUALITY','GUARANTEE'],['WINNER','GRAND PRIX','2027']]
    for i in range(6):
        x,y=1080+(i%3)*1920,1130+(i//3)*2130;G=s.grad('linear',[(0,'#fbe7a6'),(.5,'#d3a13d'),(1,'#f7dc8c')],x1=x-800,y1=y-700,x2=x+800,y2=y+700);s.group('laurel-'+str(i+1));L=[];R=690;n=[13,17,11,15,12,9][i]
        for sg in(1,-1):
            for k in range(n):
                a=90+sg*(14+136*k/(n-1));px,py=pt(x,y,R,a);d=a+sg*90;l=[230,190,270,210,240,300][i]*(1-.35*k/n);w=l*[.24,.2,.27,.32,.18,.3][i]
                L.append(leaf(px,py,l,w,d-sg*34))
                if i!=4:L.append(leaf(px,py,l*.86,w*.9,d+sg*38))
                if 0:L.append(circle(*pt(x,y,R-100,a),20))
            L.append(arcb(x,y,R,90+sg*6,90+sg*150,13));L.append(leaf(*pt(x,y,R,90+sg*150),190,42,90+sg*150+sg*90))
        q=U([g.buffer(0) for g in L]);s.add(q,G)
        a,b,c=t_[i];z=lambda f,t,m,mx:min(m,mx/sum(f.g[f.c[ord(h)]].width for h in t)*f.u)
        Bd.put(s,a,x,y-90,z(Bd,a,330,900),G);Bd.put(s,b,x,y+110,z(Bd,b,170,880),'#ffffff');Rg.put(s,c,x,y+270,z(Rg,c,115,700),G,'m',12)
        for k in range(5):s.add(nstar(x+(k-2)*105,y-430+abs(k-2)*22,44 if k!=2 else 58),G)
        s.end()
    s.save('laurel-wreath-award-badges-set.svg')
def papel():
    W,H=6000,4000;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('linear',[(0,'#fff3d6'),(1,'#ffd9a0')],x1=0,y1=0,x2=0,y2=H)+'"/>');cs=['#e6286f','#ff8a1f','#12a5a0','#7b3fc4','#f2b705','#2f9e44','#e23b2e']
    def flower(x,y,r,n):return U([A.rotate(at(A.scale(circle(0,0,1),r*.2,r*.44),x,y-r*.56),360/n*k,origin=(x,y)) for k in range(n)]+[])
    def bird(x,y,k):
        b=Polygon(bez((-60,10),(-20,-60),(60,-50),(75,-10))+bez((75,-10),(60,50),(-10,50),(-60,10))).buffer(0);h=circle(80,-42,27);be=pol((102,-52),(136,-38),(102,-30));ta=pol((-48,8),(-140,-46),(-118,4),(-146,40));w=Polygon(bez((-20,-26),(-40,-120),(20,-130),(40,-30))).buffer(0);return at(A.scale(U([b,h,be,ta,w]),k,abs(k),origin=(0,0)),x,y)
    def sheet(kind,w,h):
        P=B(0,0,w,h);n=7;P=U([P]+[circle((i+.5)*w/n,h,w/n/2) for i in range(n)]);c=[]
        for i in range(n):c.append(circle((i+.5)*w/n,h+4,w/n*.2))
        m=w/2;y=h*.46
        for i in range(14):c+=[at(dia(w*.02),w*(i+.5)/14,h*.09),at(dia(w*.02),w*(i+.5)/14,h*.86)]
        for i in range(8):c+=[at(dia(w*.024),w*.055,h*(.18+.62*i/7)),at(dia(w*.024),w*.945,h*(.18+.62*i/7))]
        if kind==0:c+=[flower(m,y,w*.27,8).difference(circle(m,y,w*.075)),circle(m,y,w*.045)]+[flower(a*w,b*h,w*.09,6) for a in(.19,.81) for b in(.22,.72)]
        if kind==1:c+=[bird(m-w*.2,y-h*.02,1.35*w/900),bird(m+w*.2,y-h*.02,-1.35*w/900),flower(m,h*.23,w*.11,6),flower(m,h*.73,w*.11,6)]+[leaf(m,h*.73,w*.26,w*.045,a) for a in(200,-20)]+[heart(m,h*.5,w*.045)]
        if kind==2:c+=[heart(m,y+10,w*.19).difference(heart(m,y+10,w*.12)),heart(m,y+10,w*.075)]+[leaf(m+sg*w*.24,h*q,w*.17,w*.04,90-sg*r) for sg in(1,-1) for q,r in((.2,40),(.42,55),(.62,75))]
        if kind==3:c+=[wedge(m,y,w*(.1+.075*k),w*(.1+.075*k)+w*.04,a+4,a+41,20) for k in range(3) for a in range(0,360,45)]+[nstar(m,y,w*.075,8,.55)]+[nstar(a*w,b*h,w*.06,5,.42) for a in(.17,.83) for b in(.2,.74)]
        return P.difference(U([q.buffer(0) for q in c]))
    w,h=900,1050;sh=[sheet(k,w,h) for k in range(4)];k=0
    for r,(y0,sag,off) in enumerate(((300,150,0),(1840,170,-480))):
        n=6 if r==0 else 7;f=lambda x:y0+sag*4*(x/W)*(1-x/W);s.group('garland-'+str(r+1));xs=np.linspace(-50,W+50,120);s.add(LineString([(x,f(x)) for x in xs]).buffer(9),'#6b3a1e')
        for i in range(n):
            x=off+45+i*(w+92) if r==0 else off+i*(w+92);a=math.degrees(math.atan2(f(x+w)-f(x),w));g=A.rotate(sh[(i+r*2)%4],a,origin=(0,0));g=at(g,x,f(x)+2);s.add(at(g,26,34),'#7a3b10',op=.16);s.add(g,cs[(i+r*3)%7]);s.add(at(A.rotate(B(0,-14,w,26),a,origin=(0,0)),x,f(x)),'#ffffff',op=.35)
        s.end()
    random.seed(3);s.group('confetti')
    for _ in range(150):x,y=random.uniform(60,W-60),random.uniform(3180,H-60);s.add(random.choice([circle(x,y,random.uniform(12,26)),A.rotate(B(x-26,y-9,x+26,y+9),random.uniform(0,180)),at(dia(24),x,y)]),random.choice(cs))
    s.end();s.save('papel-picado-fiesta-garlands.svg')
def grad():
    W,H=6000,4000;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('radial',[(0,'#1f3f74'),(1,'#0b1935')],cx=W/2,cy=H*.45,r=3600)+'"/>');G=s.grad('linear',[(0,'#ffe9ad'),(.5,'#d9a441'),(1,'#fbe19a')],x1=1200,y1=0,x2=4800,y2=H);Bd,Rg=Font(fp('Poppins-Bold.*')),Font(fp('Poppins-Medium.*'));random.seed(12);s.group('confetti')
    for _ in range(330):
        x,y=random.uniform(0,W),random.uniform(0,H)
        if abs(x-W/2)<2150 and 850<y<3500:continue
        k=random.uniform(14,40);s.add(random.choice([circle(x,y,k*.6),A.rotate(B(x-k,y-k*.35,x+k,y+k*.35),random.uniform(0,180)),nstar(x,y,k*1.2)]),random.choice(['#f3c65b','#ffffff','#5f8fe0','#ffe7a6','#d9a441']))
    s.end()
    def cap(x,y,k,rot,c1='#16181f',c2='#2b3040'):
        q=lambda g:at(A.rotate(A.scale(g,k,k,origin=(0,0)),rot,origin=(0,0)),x,y);s.add(q(Polygon([(-230,20),(230,20),(230,170)]+bez((230,170),(140,250),(-140,250),(-230,170)))),c1);s.add(q(pol((0,-150),(480,20),(0,190),(-480,20))),c2);s.add(q(pol((-480,20),(0,190),(480,20),(480,44),(0,216),(-480,44))),'#0c0e14');s.add(q(LineString([(0,20),(330,62),(338,270)]).buffer(9)),'#e5b44f');s.add(q(circle(0,20,24)),'#e5b44f');s.add(q(pol((318,262),(358,262),(384,400),(292,400))),'#e5b44f');s.add(q(rr(312,250,364,286,10)),'#f8dc93')
    s.group('main-cap');cap(W/2,830,1.75,-6);s.end();s.group('flying-caps')
    for a in((800,900,.8,-24),(5230,820,.85,20),(620,2960,.7,16),(5420,2930,.75,-18)):cap(*a)
    s.end();s.group('text');Rg.put(s,'CONGRATULATIONS',W/2,1720,250,'#ffffff','m',34);Bd.put(s,'GRADUATES',W/2,2290,590,G,'m',12);s.add(B(W/2-1650,2475,W/2-820,2486),G);s.add(B(W/2+820,2475,W/2+1650,2486),G);Rg.put(s,'CLASS OF',W/2,2540,180,'#ffffff','m',26);Bd.put(s,'2027',W/2,3230,680,G,'m',26);s.end();s.save('graduation-class-of-2027-banner.svg')
def bauhaus():
    c=600;n,m=10,7;W,H=c*n,c*m;s=S(W,H,'#f4ead5');cs=['#e4572e','#17324d','#f3a712','#2a9d8f','#f4ead5','#e9b7a0'];random.seed(31);last=None
    for j in range(m):
        s.group('row-'+str(j+1))
        for i in range(n):
            x,y=i*c,j*c;bg,a,b=random.sample(cs,3);k=random.choice([q for q in range(12) if q!=last]);last=k;q=B(x,y,x+c,y+c);s.add(q,bg);r=random.randrange(4);X=lambda g:A.rotate(g,90*r,origin=(x+c/2,y+c/2)).intersection(q);Z=lambda g,f:s.add(X(g),f);m_=(x+c/2,y+c/2)
            if k==0:Z(circle(x,y,c),a);Z(circle(x,y,c/2),b)
            if k==1:Z(circle(*m_,c/2),a);Z(circle(*m_,c/4),b)
            if k==2:Z(pol((x,y),(x+c,y),(x,y+c)),a);Z(circle(x+c*.72,y+c*.72,c*.17),b)
            if k==3:Z(circle(x,y+c/2,c/2),a);Z(circle(x+c,y+c/2,c/2),b)
            if k==4:[Z(B(x,y+c*(2*t)/6,x+c,y+c*(2*t+1)/6),a) for t in range(3)]
            if k==5:Z(circle(x,y,c/2),a);Z(circle(x+c,y+c,c/2),a);Z(circle(x+c,y,c/2),b);Z(circle(x,y+c,c/2),b)
            if k==6:[Z(circle(x+c*(u+.5)/3,y+c*(v+.5)/3,c*.1),a if (u+v)%2 else b) for u in range(3) for v in range(3)]
            if k==7:Z(circle(x,y,c).intersection(circle(x+c,y+c,c)),a)
            if k==8:[Z(circle(x+c/2,y+c,c*(3-t)/6).intersection(B(x,y,x+c,y+c)),a if t%2==0 else b) for t in range(3)];Z(B(x,y,x+c,y+c*.12),a)
            if k==9:Z(pol((x,y+c),(x+c/2,y),(x+c,y+c)),a);Z(pol((x+c/4,y+c),(x+c/2,y+c/2),(x+c*.75,y+c)),b)
            if k==10:Z(B(x,y,x+c/2,y+c/2),a);Z(B(x+c/2,y+c/2,x+c,y+c),a);Z(circle(x+c*.75,y+c*.25,c*.14),b);Z(circle(x+c*.25,y+c*.75,c*.14),b)
            if k==11:Z(circle(x+c/2,y,c/2),a);Z(circle(x+c/2,y+c/2,c/2).intersection(B(x,y+c/2,x+c,y+c)),b)
        s.end()
    s.save('bauhaus-geometric-seamless-pattern.svg')
def mother():
    W,H=6000,4000;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('linear',[(0,'#fff4f1'),(1,'#fde0dc')],x1=0,y1=0,x2=W,y2=H)+'"/>');random.seed(8);Rg=Font(fp('Poppins-Medium.*'))
    pal=[('#c2314f','#e2546f','#f58a9b','#ffc2c9'),('#d9663b','#f08a55','#ffb07c','#ffd8b5'),('#a83a78','#cc5b98','#e78fbb','#f9c9de'),('#d98a94','#efb0b6','#f9d0d2','#fff0ee')]
    def peony(x,y,r,p,rot):
        for L,(k,n,c) in enumerate(((1,9,p[0]),(.82,8,p[1]),(.62,7,p[2]),(.42,5,p[3]))):
            for i in range(n):
                a=rot+360/n*i+L*23;q=U([circle(r*k*.62,-r*k*.13,r*k*.27),circle(r*k*.62,r*k*.13,r*k*.27),pol((0,0),(r*k*.6,-r*k*.4),(r*k*.6,r*k*.4))]).buffer(6);q=at(A.rotate(q,a,origin=(0,0)),x,y);s.add(q.buffer(5).difference(q) if 0 else at(q,r*.018,r*.028),'#5b1230',op=.13);s.add(q,c)
        s.add(U([circle(*pt(x,y,r*.13*math.sqrt(i/7),i*137.5),r*.03) for i in range(16)]),'#f6c04a')
    def sprig(x,y,l,rot,c):
        P=bez((0,0),(l*.3,-l*.12),(l*.7,-l*.1),(l,l*.02));g=[LineString(P).buffer(l*.009)]
        for i in range(5,40,5):
            u=P[i]
            for sg in(1,-1):g.append(leaf(*u,l*.24*(1-i/70),l*.055,sg*48-6))
        g.append(leaf(*P[-1],l*.2,l*.045,4));s.add(at(A.rotate(U([q.buffer(0) for q in g]),rot,origin=(0,0)),x,y),c)
    gr=['#3f7d5a','#6aa277','#2c5f4a','#94bd8e'];s.group('leaves')
    for sx,sy,b in((0,0,45),(W,H,225)):
        for i in range(11):sprig(sx,sy,random.uniform(1200,1560),b-62+i*12.4,gr[i%4])
    for sx,sy,b in((W,0,135),(0,H,315)):
        for i in range(8):sprig(sx,sy,random.uniform(820,1080),b-52+i*15,gr[(i+1)%4])
    s.end();s.group('flowers')
    for x,y,r,p in((300,330,620,0),(1120,230,400,3),(260,1130,420,1),(860,830,310,2),(W-300,H-330,620,2),(W-1120,H-230,400,1),(W-260,H-1130,420,0),(W-860,H-830,310,3),(W-180,190,430,1),(W-760,170,260,0),(190,H-190,430,3),(760,H-170,260,2)):peony(x,y,r,pal[p],random.uniform(0,60))
    s.end();s.group('text');F=Font('/tmp/script.ttf') if glob.glob('/tmp/script.ttf') else Font(next(iter(glob.glob('/usr/share/fonts/**/LiberationSerif-Italic.ttf',recursive=True))));Rg.put(s,'HAPPY',W/2,1560,210,'#7c2c42','m',70);F.put(s,"Mother's Day",W/2,2160,640,'#c2314f');s.add(heart(W/2,2520,95),'#e2546f');s.add(U([B(W/2-900,2512,W/2-190,2522),B(W/2+190,2512,W/2+900,2522)]),'#c2314f');Rg.put(s,'with love and gratitude',W/2,2800,150,'#7c2c42','m',10);s.end();s.save('mothers-day-floral-card.svg')
def eco():
    W,H=6000,4500;s=S(W,H,'#f3faf2');Sb=Font(fp('Poppins-Medium.*'));D,M,L_,Y,Bl='#1f6b45','#3fa463','#a8d8a0','#f6c244','#3aa0d8'
    def ic(n):
        s_=[];a=lambda g,c:s_.append((g,c));c=circle
        if n=='Leaf':a(leaf(-150,150,430,150,-45),M);a(U([seg(16,(-185,185),(110,-110))]+[seg(11,(q,-q),(q+o,-q+p)) for q in(-70,-10,50) for o,p in((75,-0),(0,-75))]),D)
        if n=='Recycling':
            for k in range(3):a(A.rotate(U([pol((-104,-150),(46,-150),(100,-58),(48,-28),(14,-92),(-68,-92)),pol((14,-12),(136,-82),(136,58))]) ,120*k,origin=(0,18)),[D,M,'#74c27a'][k])
        if n=='Solar energy':a(c(110,-130,62),Y);a(U([seg(14,pt(110,-130,82,q),pt(110,-130,112,q)) for q in range(0,360,45)]),Y);a(pol((-150,-30),(110,-30),(170,130),(-190,130)),D);a(U([pol((-150+65*i+6,-22),(-150+65*i+59,-22),(-150+65*i+59+(i-1.5)*8,46),(-163+68*i+8,46)) for i in range(4)]+[pol((-172+78*i+8,58),(-172+78*i+68,58),(-182+85*i+72,122),(-186+87*i+8,122)) for i in range(4)]),Bl);a(U([B(-18,130,2,180),rr(-70,172,54,192,8)]),D)
        if n=='Wind power':
            a(pol((-12,-60),(12,-60),(22,190),(-22,190)),D);a(U([A.rotate(Polygon(bez((-8,-60),(-34,-120),(-14,-200),(4,-240))+[(12,-60)]),120*k,origin=(0,-60)) for k in range(3)]),M);a(c(0,-60,22),D)
        if n=='Clean water':a(Polygon(bez((0,-190),(30,-100),(125,-20),(125,60))+bez((125,60),(125,210),(-125,210),(-125,60))+bez((-125,60),(-125,-20),(-30,-100),(0,-190))).buffer(0),Bl);a(arcb(0,62,78,95,165,20),'#ffffff')
        if n=='Electric car':a(U([rr(-190,-10,190,90,36),Polygon(bez((-130,0),(-95,-90),(-80,-100),(-40,-100))+bez((40,-100),(80,-100),(105,-60),(140,0)))]),M);a(U([pol((-98,-14),(-74,-72),(-8,-72),(-8,-14)),pol((12,-14),(12,-72),(62,-72),(100,-14))]),'#e9f7ff');a(U([c(-105,92,46),c(108,92,46)]),D);a(U([c(-105,92,18),c(108,92,18)]),'#ffffff');a(pol((14,4),(-26,46),(-2,46),(-14,78),(28,34),(4,34)),Y)
        if n=='Green home':a(pol((0,-180),(200,-10),(160,-10),(160,170),(-160,170),(-160,-10),(-200,-10)).buffer(8),D);a(leaf(-70,130,220,72,-52),L_)
        if n=='Tree planting':a(rr(-18,20,18,150,6),'#8a5a35');a(U([c(0,-110,95),c(-80,-40,72),c(80,-40,72),c(0,-20,80)]),M);a(Polygon(bez((-180,175),(-90,120),(90,120),(180,175))),D)
        if n=='Energy saving':a(U([c(0,-50,130),pol((-72,50),(72,50),(50,110),(-50,110))]),Y);a(U([rr(-52,120,52,142,10),rr(-44,150,44,172,10),rr(-22,178,22,194,8)]),D);a(leaf(-44,42,170,56,-62),D)
        if n=='Bike to work':a(U([c(-110,70,85).difference(c(-110,70,68)),c(110,70,85).difference(c(110,70,68))]),D);a(U([seg(16,(-110,70),(-50,-50),(70,-50),(0,70),(-110,70)),seg(16,(0,70),(-62,-84)),seg(16,(110,70),(58,-104),(92,-116)),seg(20,(-92,-86),(-34,-86))]),M)
        if n=='Zero waste':a(U([rr(-110,-90,110,180,22),rr(-140,-132,140,-98,14),rr(-46,-168,46,-126,14)]),M);a(U([rr(q-9,-40,q+9,130,9) for q in(-56,0,56)]),'#ffffff')
        if n=='Reusable bag':a(U([rr(-125,-50,125,180,16),arcb(0,-50,66,180,360,22)]),D);a(leaf(-62,130,190,62,-48),L_)
        if n=='Clean air':[a(U([LineString([(-180,y),(l-50,y)]+[(l-50+r*C(q),y+u*r+r*N_(q)) for q in (np.linspace(T/4,-T*.42,40) if u<0 else np.linspace(-T/4,T*.42,40))]).buffer(13)]),c_) for y,l,r,u,c_ in((-55,90,52,-1,Bl),(10,170,64,-1,M),(72,70,46,1,D))]
        if n=='Low emissions':a(U([c(-95,10,72),c(0,-50,100),c(100,15,74),rr(-165,0,172,86,40)]),D);a(U([seg(20,(85,110),(85,180)),pol((47,162),(123,162),(85,212))]),M);a(U([seg(20,(-75,110),(-75,180)),pol((-113,162),(-37,162),(-75,212))]),M)
        if n=='Seedling':a(pol((-150,-10),(150,-10),(115,180),(-115,180)).buffer(10),'#8a5a35');a(U([seg(16,(0,-10),(0,-110))]),D);a(U([leaf(0,-70,165,56,-32),leaf(0,-100,150,50,-150)]),M)
        if n=='Plug and grow':a(U([rr(-78,-40,78,60,30),B(-52,-110,-28,-40),B(28,-110,52,-40)]),D);a(seg(18,(0,60),(0,185)),D);a(U([leaf(0,150,150,48,-30),leaf(0,170,140,44,-150)]),M)
        if n=='Hydropower':a(U([rr(-190,-140,-110,170,8),pol((-110,-60),(-20,170),(-110,170))]),D);[a(LineString([(-90+q*0+t,40+q+14*N_(t/26)) for t in np.linspace(30 +q*.4,280,70)]).buffer(12),Bl) for q in(0,55,110)]
        if n=='Protect nature':a(Polygon([(0,-185)]+bez((0,-185),(60,-145),(110,-135),(155,-135))+bez((155,-135),(160,30),(110,130),(0,190))+bez((0,190),(-110,130),(-160,30),(-155,-135))+bez((-155,-135),(-110,-135),(-60,-145),(0,-185))).buffer(0),D);a(leaf(-75,95,260,88,-50),L_)
        if n=='Organic food':a(U([c(-48,45,100),c(48,45,100)]).union(c(0,70,100)),'#e2574c');a(seg(17,(0,-40),(18,-120)),'#8a5a35');a(leaf(18,-90,140,46,-28),M)
        if n=='Green planet':a(c(0,0,175),Bl);a(U([Polygon(bez((-150,-60),(-90,-150),(-10,-120),(-20,-60))+bez((-20,-60),(-30,-10),(-90,0),(-80,50))+bez((-80,50),(-110,60),(-160,0),(-150,-60))).buffer(0),Polygon(bez((30,-20),(80,-70),(170,-40),(150,40))+bez((150,40),(120,120),(60,140),(50,80))+bez((50,80),(45,40),(0,20),(30,-20))).buffer(0),A.scale(c(70,-120,34),1.2,.7),A.scale(c(-40,125,34),1.3,.7)]).intersection(c(0,0,175)),M)
        return s_
    Ls=['Leaf','Recycling','Solar energy','Wind power','Clean water','Electric car','Green home','Tree planting','Energy saving','Bike to work','Zero waste','Reusable bag','Clean air','Low emissions','Seedling','Plug and grow','Hydropower','Protect nature','Organic food','Green planet']
    for i,n in enumerate(Ls):
        x,y=700+(i%5)*1150,540+(i//5)*1090;s.group(n.lower().replace(' ','-'));s.add(circle(x,y,400),'#dff1da');k=1.35
        for g,c in ic(n):s.add(at(A.scale(g.buffer(0),k,k,origin=(0,0)),x,y-6),c)
        Sb.put(s,n,x,y+530,96,'#1f4d36');s.end()
    s.save('ecology-green-energy-icons-set.svg')
if __name__=='__main__':
    for n in sys.argv[1:]:globals()[n]();print(n,flush=True)
