from v import *
from k import tulip,at
import calendar,glob
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
random.seed(21)
class Font:
    def __init__(s,p):s.f=TTFont(p);s.g=s.f.getGlyphSet();s.c=s.f.getBestCmap();s.u=s.f['head'].unitsPerEm
    def put(s,sv,t,x,y,size,fill,anchor='m',track=0):
        k=size/s.u;n=[s.c[ord(q)] for q in t];w=sum(s.g[q].width*k+track for q in n)-track;x-=w/2 if anchor=='m' else w if anchor=='e' else 0;d=''
        for q in n:p=SVGPathPen(s.g,ntos=lambda v:f'{v:.1f}');s.g[q].draw(TransformPen(p,(k,0,0,-k,x,y)));d+=p.getCommands();x+=s.g[q].width*k+track
        sv.o.append(f'<path fill="{fill}" d="{d}"/>')
def heart(x,y,r,rot=0):
    t=np.linspace(0,T,120);return A.rotate(Polygon([(x+r*16*math.sin(a)**3/17,y-r*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17) for a in t]),rot,origin=(x,y))
def valentine():
    W,H=6000,4000;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('linear',[(0,'#ffe3e6'),(1,'#ffc9d2')],x1=0,y1=0,x2=W,y2=H)+'"/>')
    s.group('waves')
    lay=[('#f9a8b8',900,0,0),('#ef6f8b',640,1.7,1),('#d93a5e',420,3.1,2),('#a81f45',210,4.4,3)]
    f=lambda x,h,p:h+130*math.sin(x/640+p)+60*math.sin(x/290+p*2)
    for c,h,p,i in lay:
        for top in(0,1):
            P=[(x,f(x,h,p+top*1.3)) for x in range(-20,W+61,30)];q=Polygon([(-20,-20)]+P+[(W+60,-20)]) if top else Polygon([(-20,H+20)]+[(x,H-y) for x,y in P]+[(W+60,H+20)])
            sh=A.translate(q,0,26 if top else -26);s.add(sh,'#7a1230',op=.13);s.add(q,c)
    s.end();s.group('hearts');pl=[]
    cols=['#d93a5e','#ef6f8b','#a81f45','#ffffff','#f9a8b8']
    for _ in range(900):
        r=random.uniform(40,230);x=random.uniform(100,W-100);y=random.uniform(150,H-150)
        if abs(x-W/2)/2000+abs(y-H/2)/900<1.0 or any(math.hypot(x-a,y-b)<(r+q)*1.12 for a,b,q in pl) or len(pl)>=64:continue
        pl.append((x,y,r))
        a=random.uniform(-24,24);c=random.choice(['#ffffff','#ffe1e6','#ffd0d8'] if y<1000 or y>H-1000 else ['#d93a5e','#a81f45','#ef5f7f','#ffffff']);s.add(heart(x+r*.07,y+r*.1,r,a),'#7a1230',op=.16);s.add(heart(x,y,r,a),c)
        if r>95:s.add(A.rotate(LineString(bez((x-r*.62,y-r*.12),(x-r*.68,y-r*.42),(x-r*.5,y-r*.6),(x-r*.3,y-r*.6))).buffer(r*.045),a,origin=(x,y)),'#ffffff',op=.55 if y>=1000 and y<=H-1000 and c!='#ffffff' else .01)
    s.end();s.save('valentine-paper-hearts.svg')
def march():
    W,H=5000,5000;s=S(W,H,'#fdf3ee');s.group('eight')
    ring=lambda x,y,r,w:circle(x,y,r).difference(circle(x,y,r-w));e=U([ring(2500,1560,820,230),ring(2500,3010,1020,260)])
    s.add(at(e,34,44),'#b5475f',op=.18);s.add(e,s.grad('linear',[(0,'#ff8fa3'),(1,'#d9486e')],x1=1500,y1=700,x2=3500,y2=4000));s.end()
    s.group('mimosa')
    def sprig(x,y,L,a):
        p=bez((0,0),(L*.1,-L*.35),(L*.05,-L*.7),(L*.25,-L));s.add(at(A.rotate(LineString(p).buffer(13),a,origin=(0,0)),x,y),'#5f9b57')
        for k in range(26):
            i=int(8+k*1.2);px,py=p[min(i,39)];q=A.rotate(Point(px+random.uniform(-1,1)*L*.17,py+random.uniform(-1,1)*L*.08),a,origin=(0,0));r=random.uniform(38,66);s.add(circle(x+q.x,y+q.y,r),random.choice(['#ffd43b','#ffc21f','#ffe37a']))
        for k in range(5):
            px,py=p[3+k*4];sg=1 if k%2 else -1;lf=Polygon(bez((0,0),(L*.1*sg,-L*.02),(L*.2*sg,-L*.1),(L*.27*sg,-L*.2))+bez((L*.27*sg,-L*.2),(L*.12*sg,-L*.16),(L*.03*sg,-L*.1),(0,0))).buffer(0);s.add(at(A.rotate(at(lf,px,py),a,origin=(0,0)),x,y),'#7bb56d')
    sprig(1760,2560,1050,-34);sprig(1830,2480,720,-68);sprig(3240,2560,1050,24);sprig(3170,2480,720,58);s.end();s.group('tulips')
    P=[('#ef3b46','#c5202f'),('#ff8fa3','#e0607e'),('#ffb02e','#ef8a17'),('#b77ae0','#9456c4'),('#ffffff','#f3d9de')]
    L=[(250+k*300+random.uniform(-50,50),5080,random.uniform(1500,2050) if abs(250+k*300-2500)>1000 else random.uniform(1050,1350)) for k in range(16)]
    for i,(x,y,h) in enumerate(sorted(L,key=lambda q:-q[2])):tulip(s,x,y,h,*P[i%5],lean=(2500-x)*-.06)
    s.end();s.group('petals')
    for _ in range(26):
        x,y=random.uniform(200,4800),random.uniform(200,2900)
        if e.distance(Point(x,y))>130:s.add(heart(x,y,random.uniform(28,60),random.uniform(0,360)),random.choice(['#ffb3c1','#ff8fa3','#ffd6dd']))
    s.end();s.save('womens-day-8-march-tulips.svg')
def lunar():
    W,H=6000,4000;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('radial',[(0,'#d8232f'),(1,'#8f0f1c')],cx=3000,cy=1700,r=3600)+'"/>')
    G=s.grad('linear',[(0,'#ffe9a6'),(.5,'#eebb4d'),(1,'#c98a25')],x1=0,y1=0,x2=W,y2=H);s.group('scales');r=250;g=[]
    for j in range(-1,18):
        for i in range(-1,14):
            x,y=i*2*r+(r if j%2 else 0),H-j*r*.5
            if y>2150:g.append((x,y,j))
    for x,y,j in sorted(g,key=lambda q:q[1]):
        al=1 if y>2900 else max(0,(y-2100)/800)
        if al<=.05:continue
        for k,q in((1,'#a51522'),(.96,'#8f0f1c'),(.74,'#a51522'),(.70,'#8f0f1c'),(.48,'#a51522'),(.44,'#8f0f1c'),(.22,'#a51522')):s.add(Point(x,y).buffer(r*k,14),q,op=round(al,2) if al<1 else None)
    s.end();s.group('moon');s.add(circle(3000,1750,980),'#f7d98a',op=.16);s.add(circle(3000,1750,900).difference(circle(3000,1750,872)),G);s.end()
    def cloud(x,y,k,sg=1):
        b=U([circle(-330,0,150),circle(-110,-90,210),circle(170,-40,180),circle(380,20,120),B(-480,0,500,130).buffer(20)]);q=[]
        for a,c,r_ in((-110,-70,140),(175,-25,110),(-325,20,90)):q.append(spiral(a,c,r_,1.6,math.pi/2,26,20,1))
        t=lambda z:at(A.scale(z,k*sg,k,origin=(0,0)),x,y)
        s.add(t(b.buffer(22)),G);s.add(t(b),'#b81a27');s.add(t(U(q)),G)
    s.group('clouds');cloud(900,2650,1.5);cloud(5150,2520,1.6,-1);cloud(2100,3300,1.15,-1);cloud(4150,3420,1.25);cloud(480,1250,.8,-1);cloud(5600,1080,.8);s.end();s.group('lanterns')
    def lan(x,y,w):
        s.add(B(x-7,0,x+7,y+40),G);h=w*.82;e=A.scale(circle(x,y+h/2+50,w/2),1,.82,origin=(x,y+h/2+50));s.add(e.buffer(14),G);s.add(e,s.grad('radial',[(0,'#ff6b4a'),(1,'#d11e2b')],cx=x,cy=y+h/2+50,r=w*.55))
        for a in(.66,.32):q=A.scale(e,a,1,origin=(x,y+h/2+50));s.add(q.boundary.buffer(6),G)
        for yy in(y+34,y+h+34):s.add(B(x-w*.22,yy,x+w*.22,yy+34),G)
        s.add(U([B(x+d-5,y+h+68,x+d+5,y+h+68+w*(.52-abs(d)/w*.7)) for d in np.linspace(-w*.15,w*.15,9)]),'#ffcf5c')
    for x,y,w in((760,380,620),(1500,150,460),(4500,150,460),(5240,380,620),(2130,60,300),(3870,60,300)):lan(x,y,w)
    s.end();s.group('blossom')
    def fl(x,y,r,a):
        s.add(U([circle(x+r*.62*math.cos(a+k*T/5),y+r*.62*math.sin(a+k*T/5),r*.42) for k in range(5)]),'#ffd9dc');s.add(circle(x,y,r*.3),'#f2788a')
        for k in range(5):s.add(circle(x+r*.46*math.cos(a+(k+.5)*T/5),y+r*.46*math.sin(a+(k+.5)*T/5),r*.06),'#ffcf5c')
    for sg in(1,-1):
        X=lambda v:v if sg>0 else W-v
        for p,w in(((( -40,4050),(600,3700),(700,3300),(1350,3150)),30),(((620,3600),(900,3650),(1200,3500),(1500,3560)),20)):
            b=[(X(x),y) for x,y in bez(*p)];s.add(LineString(b).buffer(w),'#5b2a12')
            for k in range(6,40,5):fl(b[k][0]+random.uniform(-40,40),b[k][1]+random.uniform(-70,40),random.uniform(80,130),random.uniform(0,6))
    s.end();s.save('lunar-new-year-lanterns.svg')
def cal():
    p=lambda n:next(iter(glob.glob('/usr/share/fonts/**/'+n,recursive=True)));R_,M_,D_=Font(p('Inter-Regular.*')),Font(p('Inter-SemiBold.*')),Font(p('Inter-Bold.*'))
    W,H=6000,4300;s=S(W,H,'#ffffff');s.group('header');D_.put(s,'2027',360,560,430,'#17324d','s',8);s.add(B(360,660,W-360,672),'#17324d');s.end()
    C_=['#4a90c2','#4a90c2','#4fae7b','#4fae7b','#4fae7b','#f2a93b','#f2a93b','#f2a93b','#d9673b','#d9673b','#d9673b','#4a90c2'];calendar.setfirstweekday(0)
    cw=(W-720-3*200)/4;ch=1090
    for m in range(12):
        x,y=360+(m%4)*(cw+200),840+(m//4)*(ch+40);s.group(calendar.month_name[m+1].lower());s.add(B(x,y-8,x+46,y+76),C_[m]);M_.put(s,calendar.month_name[m+1],x+80,y+72,96,'#17324d','s');q=cw/7
        for d,t in enumerate(['M','T','W','T','F','S','S']):M_.put(s,t,x+q*(d+.5),y+210,54,'#7d8fa3' if d<5 else C_[m])
        for i,wk in enumerate(calendar.Calendar(0).monthdayscalendar(2027,m+1)):
            for d,n in enumerate(wk):
                if n:R_.put(s,str(n),x+q*(d+.5),y+330+i*118,66,'#24384c' if d<5 else C_[m])
        s.end()
    s.save('calendar-2027-week-monday.svg')
if __name__=="__main__":valentine();march();lunar();cal()
