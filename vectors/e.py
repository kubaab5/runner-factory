from v import *
from m import Font
import glob
at=lambda g,x,y:A.translate(g,x,y)
rr=lambda x0,y0,x1,y1,r:B(x0+r,y0+r,x1-r,y1-r).buffer(r,32)
fp=lambda n:next(iter(glob.glob('/usr/share/fonts/**/'+n,recursive=True)))
def tape():
    W,H=6000,4400;s=S(W,H,'#ffffff');Y,K,Rd,Wh,Gr='#ffc800','#16181d','#e0202c','#ffffff','#12843f'
    Bd=Font(fp('Inter-Bold.*'));h=330;rows=[('d',Y,K,None),('d',Wh,Rd,None),('chev',Y,K,None),('text',Y,K,'CAUTION'),('text',Rd,Wh,'DANGER'),('sq',Wh,K,None),('d',Wh,Gr,None),('text',K,Y,'DO NOT ENTER')]
    for i,(k,bg,fg,t) in enumerate(rows):
        y=220+i*(h+178);s.group(f'tape-{i+1}');R=B(0,y,W,y+h);s.add(R,bg);P=[]
        if k=='d':
            p=300
            for q in range(-2,W//p+2):P.append(Polygon([(q*p,y+h),(q*p+p/2,y+h),(q*p+p/2+h,y),(q*p+h,y)]))
        elif k=='chev':
            p=300
            for q in range(-2,W//p+2):P.append(Polygon([(q*p,y),(q*p+p/2,y),(q*p+p/2+h/2,y+h/2),(q*p+p/2,y+h),(q*p,y+h),(q*p+h/2,y+h/2)]))
        elif k=='sq':
            p=W/54
            for a in range(54):
                for b in range(3):
                    if (a+b)%2==0:P.append(B(a*p,y+b*h/3,a*p+p,y+b*h/3+h/3))
        else:
            P+=[B(0,y+24,W,y+44),B(0,y+h-44,W,y+h-24)]
        s.add(U(P).intersection(R),fg)
        if t:
            n={'CAUTION':4,'DANGER':4,'DO NOT ENTER':3}[t];p=W/n
            for q in range(n):Bd.put(s,t,(q+.5)*p,y+h/2+66,182,fg,'m',8);s.add(at(Polygon([(-52,46),(52,46),(0,-52)]).buffer(16).difference(U([rr(-9,-22,9,14,8),circle(0,32,10)])),q*p if q else 0,y+h/2),fg)
            s.add(at(Polygon([(-52,46),(52,46),(0,-52)]).buffer(16).difference(U([rr(-9,-22,9,14,8),circle(0,32,10)])),W,y+h/2),fg)
        s.end()
    s.save('hazard-warning-tape-seamless-set.svg')
def topo():
    import contourpy
    W,H=6000,4000;rng=np.random.default_rng(8);nx,ny=301,201;X,Y_=np.meshgrid(np.linspace(0,1.5,nx),np.linspace(0,1,ny));Z=np.zeros_like(X)
    for _ in range(26):cx,cy,r,a=rng.uniform(-.1,1.6),rng.uniform(-.1,1.1),rng.uniform(.12,.34),rng.uniform(-1,1.3);th=rng.uniform(0,3);u=(X-cx)*math.cos(th)+(Y_-cy)*math.sin(th);w=-(X-cx)*math.sin(th)+(Y_-cy)*math.cos(th);Z+=a*np.exp(-(u*u/(r*1.5)**2+w*w/r**2))
    Z=(Z-Z.min())/(Z.max()-Z.min());g=contourpy.contour_generator(np.linspace(0,W,nx),np.linspace(0,H,ny),Z);s=S(W,H,'#0f2a2e');n=26
    ramp=[(15,42,46),(27,88,84),(74,140,110),(176,186,120),(240,214,150)]
    def col(t):t=min(max(t,0),.9999)*4;i=int(t);return '#%02x%02x%02x'%tuple(round(ramp[i][k]+(ramp[i+1][k]-ramp[i][k])*(t-i)) for k in range(3))
    s.group('elevation')
    for k in range(1,n):
        P=[]
        ln=[LineString(l) for l in g.lines(k/n) if len(l)>3]
        f=contourpy.contour_generator(np.linspace(0,W,nx),np.linspace(0,H,ny),Z,fill_type='OuterOffset').filled(k/n,2)
        for pts,off in zip(*f):r=[pts[off[a]:off[a+1]] for a in range(len(off)-1)];P.append(Polygon(r[0],r[1:]).buffer(0))
        s.add(U(P).simplify(1.2),col(k/n*.98));s.add(U([l.simplify(1.2).buffer(7 if k%5==0 else 3.2,4) for l in ln]),'#fff4d2' if k%5==0 else '#0a1f22',op=.8 if k%5==0 else .45)
    s.end();s.save('topographic-contour-map-background.svg')
def wagara():
    c,gap,m=1240,150,220;W,H=2*m+4*c+3*gap,2*m+2*c+gap;s=S(W,H,'#fbf6ea');C=[('#1f3b63','#f4ead2'),('#b3262e','#f9e6c4'),('#2f5d50','#ecdcae'),('#e9b44c','#7a2a1c'),('#5b3a6b','#f3dce0'),('#23262e','#d8b36a'),('#d9694a','#fff0dc'),('#7fa6a0','#ffffff')]
    def seig(p):
        r=p;g=[]
        for j in range(0,int(c/(r/2))+3):
            for i in range(-1,int(c/(2*r))+2):g.append((i*2*r+(r if j%2 else 0),j*r/2+r*.0))
        out=None
        for x,y in g:                                   # painter's order: later scales cover earlier ones
            d=circle(x,y,r);rg=U([circle(x,y,r*a).difference(circle(x,y,r*b)) for a,b in((.98,.86),(.72,.6),(.46,.34),(.2,0))]);out=rg if out is None else U([out.difference(d),rg])
        return out
    def asa(p):
        g=[];h=p*math.sqrt(3)/2
        for j in range(-1,int(c/h)+2):
            for i in range(-1,int(c/p)+2):
                x,y=i*p+(p/2 if j%2 else 0),j*h
                for t in([(x,y),(x+p,y),(x+p/2,y+h)],[(x,y),(x+p,y),(x+p/2,y-h)]):
                    q=np.mean(t,0)
                    for a in range(3):g+=[LineString([t[a],t[(a+1)%3]]),LineString([t[a],q])]
        return U(g).buffer(9)
    def ship(p):return U([circle(i*p+(p/2 if j%2 else 0),j*p/2,p*.7071/2*1.4142/1.0).boundary for j in range(-1,int(c/p*2)+3) for i in range(-1,int(c/p)+2)]).buffer(11)
    def yaga(p):
        g=[];h=p*2.2
        for i in range(int(c/p)+1):
            for j in range(-1,int(c/h)+2):
                y=j*h+(h/2 if i%2 else 0);x=i*p;q=p/2-9
                g+=[Polygon([(x+9,y),(x+p/2-5,y+q),(x+p/2-5,y+q+h*.45),(x+9,y+h*.45)]),Polygon([(x+p-9,y),(x+p/2+5,y+q),(x+p/2+5,y+q+h*.45),(x+p-9,y+h*.45)])]
        return U(g)
    def ichi(p):return U([B(i*p,j*p,i*p+p,j*p+p) for i in range(int(c/p)+1) for j in range(int(c/p)+1) if (i+j)%2==0])
    def kik(p):
        g=[];h=p*1.5
        for j in range(-1,int(c/h)+2):
            for i in range(-1,int(c/(p*math.sqrt(3)))+2):
                x,y=i*p*math.sqrt(3)+(p*math.sqrt(3)/2 if j%2 else 0),j*h;hx=lambda r:Polygon([(x+r*math.cos(T*k/6+T/12),y+r*math.sin(T*k/6+T/12)) for k in range(6)])
                g+=[hx(p).difference(hx(p*.88)),hx(p*.68).difference(hx(p*.58))]+[circle(x+p*.2*math.cos(T*k/6),y+p*.2*math.sin(T*k/6),p*.1) for k in range(6)]
        return U(g)
    def uro(p):h=p*.866;return U([Polygon([(i*p+(p/2 if j%2 else 0),(j+1)*h),(i*p+p+(p/2 if j%2 else 0),(j+1)*h),(i*p+p/2+(p/2 if j%2 else 0),j*h)]) for j in range(int(c/h)+1) for i in range(-1,int(c/p)+1)])
    def tatewaku(p):
        g=[];t=np.linspace(-100,c+100,220)
        for i in range(-1,int(2*c/p)+3):
            L_=np.c_[i*p/2+(-1)**i*p*.19*np.sin(t*T/(p*2.5)),t];g.append(LineString(L_).buffer(11));g.append(LineString(L_+[(-1)**i*0+26,0]).buffer(4))
        return U(g)
    F=[seig(124),asa(248),ship(248),yaga(155),ichi(155),kik(119.3),uro(155),tatewaku(248)];N=['seigaiha','asanoha','shippo','yagasuri','ichimatsu','kikko','uroko','tatewaku']
    for i,f in enumerate(F):
        x,y=m+(i%4)*(c+gap),m+(i//4)*(c+gap);R=rr(x,y,x+c,y+c,70);s.group(N[i]);s.add(R,C[i][0]);s.add(at(f,x,y).intersection(R),C[i][1]);s.end()
    s.save('japanese-wagara-patterns-set.svg')
def badges():
    W,H=6000,4200;s=S(W,H,'#ffffff');Bd,Sb=Font(fp('Inter-Bold.*')),Font(fp('Inter-SemiBold.*'));K='#141821'
    burst=lambda x,y,r,n,q:nstar(x,y,r,n,q)
    scal=lambda x,y,r,n:U([circle(x,y,r*.94)]+[circle(x+r*.9*math.cos(T*k/n),y+r*.9*math.sin(T*k/n),r*math.pi/n*.98) for k in range(n)])
    cx=[800,2270,3730,5200];y1,y2,y3=800,2150,3420;f='#ffffff'
    s.group('discount-10');s.add(burst(cx[0],y1,620,24,.88),'#e5243b');s.add(circle(cx[0],y1,490).boundary.buffer(7),f);Sb.put(s,'UP TO',cx[0],y1-190,110,f,'m',10);Bd.put(s,'10%',cx[0],y1+110,350,f);Sb.put(s,'OFF',cx[0],y1+290,150,f,'m',14);s.end()
    s.group('discount-25');s.add(scal(cx[1],y1,600,20),'#ffb400');s.add(circle(cx[1],y1,480),K);Bd.put(s,'25%',cx[1],y1+60,350,'#ffb400');Sb.put(s,'DISCOUNT',cx[1],y1+230,112,f,'m',8);s.end()
    s.group('discount-50');s.add(circle(cx[2],y1,610),'#0d8a5b');s.add(circle(cx[2],y1,560).boundary.buffer(9),f);s.add(U([nstar(cx[2]+d,y1-330+abs(d)*.18,58) for d in(-190,0,190)]),'#ffd64a');Bd.put(s,'50%',cx[2],y1+110,370,f);Sb.put(s,'OFF',cx[2],y1+320,160,f,'m',14);s.end()
    s.group('discount-70');s.add(burst(cx[3],y1,630,12,.80),K);s.add(burst(cx[3],y1,560,12,.80),'#ff5a1f');Bd.put(s,'70%',cx[3],y1+70,330,f);Sb.put(s,'SALE',cx[3],y1+235,140,f,'m',14);s.end()
    def tag(x,y,c_,a,b):
        g=Polygon([(x-360,y-250),(x+510,y-250),(x+510,y+250),(x-360,y+250),(x-590,y+60),(x-590,y-60)]).buffer(50,32).difference(circle(x-470,y,52));s.add(g,c_);Bd.put(s,a,x+80,y+40,230,f);Sb.put(s,b,x+80,y+185,104,f,'m',6)
    s.group('tag-new');tag(cx[0],y2,'#2457d6','NEW','ARRIVAL');s.end()
    s.group('tag-hot');tag(cx[1],y2,'#c2185b','HOT','PRICE');s.end()
    s.group('ribbon-best-seller');x,y=(cx[2]+cx[3])/2,y2
    for sg in(1,-1):s.add(Polygon([(x+sg*900,y-90),(x+sg*1330,y-90),(x+sg*1200,y+110),(x+sg*1330,y+310),(x+sg*900,y+310)]),'#8f1424');s.add(Polygon([(x+sg*900,y+210),(x+sg*1060,y+210),(x+sg*900,y+310)]),'#5d0a16')
    s.add(B(x-1060,y-210,x+1060,y+210),'#d81f38');s.add(U([B(x-1060,y-176,x+1060,y-164),B(x-1060,y+164,x+1060,y+176)]),'#ffd64a');Bd.put(s,'BEST SELLER',x,y+82,236,f,'m',10);s.end()
    s.group('coupon');x,y=cx[0]+735,y3;g=rr(x-1350,y-370,x+1350,y+370,60).difference(U([circle(x+640,y-370,90),circle(x+640,y+370,90)]));s.add(g,'#ff8a00');s.add(U([rr(x+632,y-250+k*74,x+648,y-206+k*74,8) for k in range(7)]),f);Bd.put(s,'SPECIAL OFFER',x-350,y-10,200,f);Sb.put(s,'LIMITED TIME ONLY',x-350,y+150,110,f,'m',8);Bd.put(s,'-30%',x+995,y+68,190,f);s.end()
    s.group('guarantee');x=cx[2];
    for sg in(1,-1):s.add(Polygon([(x+sg*60,y3+200),(x+sg*330,y3+80),(x+sg*430,y3+600),(x+sg*300,y3+520),(x+sg*200,y3+620)]),'#a87410')
    s.add(burst(x,y3-60,470,36,.93),'#e0a526');s.add(circle(x,y3-60,370),'#fff3d0');Bd.put(s,'100%',x,y3-40,200,'#7a4d00');Sb.put(s,'QUALITY',x,y3+80,108,'#7a4d00','m',6);s.end()
    s.group('free-delivery');x=cx[3];s.add(circle(x,y3-10,520),'#1f9ec9');v=U([rr(x-330,y3-230,x+70,y3+90,24),Polygon([(x+95,y3-130),(x+225,y3-130),(x+330,y3-10),(x+330,y3+90),(x+95,y3+90)]).buffer(16)]).difference(Polygon([(x+140,y3-90),(x+212,y3-90),(x+275,y3-10),(x+140,y3-10)]));v=v.difference(U([circle(x-190,y3+100,86),circle(x+205,y3+100,86)]));s.add(U([v]+[circle(x+d,y3+100,60).difference(circle(x+d,y3+100,24)) for d in(-190,205)]),f);Bd.put(s,'FREE DELIVERY',x,y3+290,96,f);s.end()
    s.save('sale-badges-labels-set.svg')
def eggs():
    random.seed(4);W,H=6000,4000;s=S(W,H,'#fff8ec');C=['#ff8fa3','#ffc94d','#7cc6a4','#7db7e8','#b79be6','#ff9d6c'];D=['#d9486e','#e08a00','#2f8f68','#2f74b8','#7a55c2','#d9592a']
    t=np.linspace(0,T,160,endpoint=False);E=Polygon([(330*math.sin(a)*(1-.0*math.cos(a)),-(430 if math.cos(a)>0 else 350)*math.cos(a)) for a in t])
    def deco(i,x,y,c,d):
        g=[];h=[]
        if i==0:g=[B(-400,k,400,k+46) for k in(-260,-130,0,130,260)]
        elif i==1:g=[circle(a+(70 if j%2 else 0),b,34) for j,b in enumerate(range(-380,340,110)) for a in range(-420,430,140)]
        elif i==2:
            for b in(-190,120):g.append(LineString([(-400+k*80,b+(50 if k%2 else -50)) for k in range(11)]).buffer(24,join_style=2))
            h=[circle(a,-35,30) for a in range(-300,310,100)]
        elif i==3:
            for (a,b) in((-150,-130),(130,-220),(120,70),(-130,170),(0,-20)):g+=[circle(a+44*math.cos(T*k/6),b+44*math.sin(T*k/6),28) for k in range(6)];h.append(circle(a,b,24))
        elif i==4:g=[LineString([(a,60*math.sin(a/64)+b) for a in range(-400,401,16)]).buffer(17) for b in(-270,-150,-30,90,210)]
        elif i==5:g=[B(-400,-60,400,80)];h=[A.translate(dq,a,10) for a in range(-280,290,112) for dq in[Polygon([(0,-52),(44,0),(0,52),(-44,0)])]]
        elif i==6:g=[LineString([(a-700,-500),(a+300,500)]).buffer(20) for a in range(-200,1000,130)]+[LineString([(a+700,-500),(a-300,500)]).buffer(20) for a in range(-1000,300,130)]
        elif i==7:g=[nstar(a,b,58,5) for a,b in((-130,-150),(100,-250),(150,-50),(-20,40),(-190,80),(100,190),(-80,250))]
        elif i==8:g=[B(-400,-50,400,50)];h=[Polygon([(a-50,-50),(a,50),(a+50,-50)]) for a in range(-300,310,100)]+[circle(a,b,24) for a in range(-280,290,93) for b in(-120,120)]
        else:g=[circle(0,0,r).difference(circle(0,0,r-34)) for r in(90,190,290,390,490)]
        return U(g),(U(h) if h else None)
    k=0
    for r_ in range(2):
        for q in range(5):
            x,y=740+q*1130,1040+r_*1450;c,d=C[k%6],D[(k*5+2)%6];s.group(f'egg-{k+1}');Z=1.32;at=lambda g,a,b:A.translate(A.scale(g,Z,Z,origin=(0,0)),x+(a-x)*Z,y+(b-y)*Z);s.add(at(A.scale(circle(0,0,1),290,46),x,y+385),'#d8c4a0',op=.6);s.add(at(E,x,y),c);g,h=deco(k,x,y,c,d);s.add(at(g.intersection(E),x,y),'#fffdf6' if k%2==0 else d)
            if h is not None:s.add(at(h.intersection(E),x,y),d if k%2==0 else '#fffdf6')
            sh=E.difference(A.translate(A.scale(E,1.02,1.02),-70,-50));s.add(at(sh,x,y),'#5a2a40',op=.16);s.add(at(A.rotate(A.scale(circle(0,0,1),52,120),24,origin=(0,0)),x-165,y-215),'#ffffff',op=.5);s.end();k+=1
    s.group('grass');P=[]
    for x in range(-20,W+40,34):hh=random.uniform(110,330);l=random.uniform(-70,70);P.append(Polygon([(x-22,H+5),(x+22,H+5),(x+l,H-hh)]))
    s.add(U(P[::2]),'#5fae5c');s.add(U(P[1::2]),'#87c96b');s.end();s.save('easter-eggs-set.svg')
if __name__=='__main__':
    import sys
    for n in sys.argv[1:] or ['tape','topo','wagara','badges','eggs']:globals()[n]();print(n)
