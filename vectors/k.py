from v import *
random.seed(9)
def horn(h,w=.13,curl=.24,turns=1.3,leaf=True,tip=True):
    """ram's horn motif, base at the origin, pointing up, about h tall"""
    r=h*curl;y=-(h-r*1.05);g=[Polygon([(-h*w*.62,0),(h*w*.62,0),(h*w*.5,y),(-h*w*.5,y)])]
    R_=spiral(r+h*.0,y,r,turns,math.pi,h*w,h*w*.55,1);g+=[R_,A.scale(R_,-1,1,origin=(0,0))]
    if tip:g.append(Polygon([(0,-h*1.13),(h*.085,-h*.99),(0,-h*.85),(-h*.085,-h*.99)]))
    if leaf:
        q=h*.13;l=spiral(q+h*.02,-h*.30,q,1.05,math.pi*.98,h*w*.62,h*w*.42,1);g+=[l,A.scale(l,-1,1,origin=(0,0))]
    return U(g)
def rose(h,n=4,rot=0,**k):return U([A.rotate(horn(h,**k),rot+360/n*i,origin=(0,0)) for i in range(n)]+[B(-h*.12,-h*.12,h*.12,h*.12)])
def dia(r):return Polygon([(0,-r),(r,0),(0,r),(-r,0)])
at=lambda g,x,y:A.translate(g,x,y)
def shyrdak():
    c=1250;n=4;W=c*n;s=S(W,W,'#7d1420');big=rose(455);sm_=rose(345,4,45,leaf=False)
    A_,B_,C_,D_,E_=[[] for _ in range(5)]
    for i in range(n+1):
        for j in range(n+1):
            x,y=i*c,j*c
            if i<n and j<n:
                m=(x+c/2,y+c/2);A_.append(at(dia(c*.5),*m));B_.append(at(big,*m));E_.append(at(dia(46),*m))
            C_.append(at(sm_,x,y));D_.append(at(dia(40),x,y))
    d=U(A_);line=d.boundary
    s.group('ground');s.add(d,'#1d1a22');s.end()
    s.group('horns');s.add(U(B_),'#f3e2c0');s.add(U(E_),'#c5202f');s.add(U(C_),'#f0a030');s.add(U(D_),'#7d1420');s.end()
    e=U([LineString([(i*c-W,0),(i*c,W)]) for i in ()]) if 0 else None
    k=U([at(dia(c*.5),(i+.5)*c,(j+.5)*c).boundary for i in range(-1,n+1) for j in range(-1,n+1)])
    s.group('stitch');s.add(k.buffer(19,join_style=2),'#f3e2c0');s.add(k.buffer(8,join_style=2),'#c5202f');s.end();s.save('kyrgyz-shyrdak-seamless.svg')
def borders():
    W,H=6000,4370;s=S(W,H,'#fffaf0');rows=[(330,420,'#b51f2e','#fff1d6','#1d1a22'),(980,420,'#17456b','#ffd98a','#d9822b'),(1630,420,'#1f6b4f','#fff1d6','#f0a030'),(2280,420,'#1d1a22','#f0a030','#c5202f'),(2930,420,'#d9822b','#4a1016','#fff1d6'),(3580,420,'#6b1f4b','#ffd9b0','#f0a030')]
    x0,x1=300,W-300;L=x1-x0
    for i,(y,h,bg,fg,ac) in enumerate(rows):
        s.group(f'border-{i+1}');s.add(B(x0,y,x1,y+h+60),bg);s.add(U([B(x0,y,x1,y+22),B(x0,y+h+38,x1,y+h+60)]),fg if i==4 else ac);yb,yt=y+h+38,y+22;H_=yb-yt;g=[];a=[]
        if i==0:
            n=12;p=L/n
            for k in range(n):x=x0+(k+.5)*p;g.append(at(horn(H_*.80),x,yb-10))
            for k in range(1,n):x=x0+k*p;a.append(at(A.rotate(horn(H_*.46,leaf=False),180,origin=(0,0)),x,yt+8))
        elif i==1:
            n=18;p=L/n
            for k in range(n):
                x=x0+(k+.5)*p;q=horn(H_*.74,leaf=False,curl=.25);g.append(at(q,x,yb-6) if k%2 else at(A.rotate(q,180,origin=(0,0)),x,yt+6))
        elif i==2:
            n=11;p=L/n
            for k in range(n):x=x0+(k+.5)*p;g.append(at(rose(H_*.44),x,(yb+yt)/2))
            for k in range(1,n):a.append(at(dia(H_*.17).difference(dia(H_*.09)),x0+k*p,(yb+yt)/2));a.append(at(dia(H_*.05),x0+k*p,(yb+yt)/2))
        elif i==3:               # running wave with curls
            n=15;p=L/n
            for k in range(n):
                x=x0+(k+.5)*p;r=H_*.30;g.append(spiral(x-p*.02,yt+H_*.52,r,1.55,math.pi*.5,H_*.15,H_*.08,1));g.append(Polygon([(x-p*.5,yb-2),(x+p*.5,yb-2),(x+p*.1,yt+H_*.52+r*1.12),(x-p*.02,yt+H_*.52+r*.8),(x-p*.2,yt+H_*.52+r*1.05)]))
            a=[Polygon([(x0+k*p-p*.13,yt+4),(x0+k*p+p*.13,yt+4),(x0+k*p,yt+H_*.25)]) for k in range(1,n)]
        elif i==4:
            n=14;p=L/n
            for k in range(n):
                x=x0+(k+.5)*p;g.append(at(U([horn(H_*.47,leaf=False),A.rotate(horn(H_*.47,leaf=False),180,origin=(0,0))]),x,(yb+yt)/2))
            a=[at(dia(H_*.13),x0+k*p,(yb+yt)/2+d) for k in range(1,n) for d in(-H_*.27,0,H_*.27)]
        else:
            n=9;p=L/n
            for k in range(n):
                x=x0+(k+.5)*p;q=A.scale(horn(H_*.8),1.0,1,origin=(0,0));g.append(at(q,x,yb-6))
                for sg in(-1,1):a.append(at(A.rotate(horn(H_*.5,leaf=False),sg*32,origin=(0,0)),x+sg*p*.20,yb-6))
        R=B(x0,yt,x1,yb);s.add(U(a).intersection(R),ac if i not in(2,) else ac);s.add(U(g).intersection(R),fg);s.end()
    s.save('central-asian-borders-set.svg')
def tulip(s,x,y,h,c1,c2,lean=0):
    st=LineString(bez((x,y),(x+lean*.2,y-h*.3),(x+lean,y-h*.45),(x+lean,y-h*.68))).buffer(h*.018);s.add(st,'#2f7d3b')
    for sg,k in((-1,.62),(1,.5)):
        a,b=(x,y),(x+sg*h*.26,y-h*k);s.add(Polygon(bez(a,(x+sg*h*.02,y-h*.3),(x+sg*h*.12,y-h*.5),b)+bez(b,(x+sg*h*.22,y-h*.2),(x+sg*h*.1,y-h*.05),a)),'#3f9a4a' if sg<0 else '#2f8540')
    X,Y=x+lean,y-h*.64;w=h*.17
    pet=lambda dx,W_,T_:Polygon(bez((X,Y),(X+dx-W_*1.2,Y-h*.02),(X+dx-W_,Y-h*.22),(X+dx,Y-T_))+bez((X+dx,Y-T_),(X+dx+W_,Y-h*.22),(X+dx+W_*1.2,Y-h*.02),(X,Y)))
    s.add(U([pet(-w*.62,w*.6,h*.33),pet(w*.62,w*.6,h*.33)]),c2);s.add(pet(0,w*.78,h*.31),c1)
def nooruz():
    W,H=6000,4000;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('linear',[(0,'#8fd3f4'),(.7,'#e6f7ef')],x1=0,y1=0,x2=0,y2=2600)+'"/>')
    s.group('sun');X,Y=4650,760;s.add(U([A.rotate(Polygon([(X-34,Y-400),(X+34,Y-400),(X,Y-560)]),i*22.5,origin=(X,Y)) for i in range(16)]),'#ffc83d');s.add(circle(X,Y,330),'#ffd75e');s.add(circle(X,Y,270),'#ffe48c');s.end()
    s.group('mountains')
    def rng(pts,c,snow,cs):
        p=Polygon([(-50,2900)]+pts+[(W+50,2900)]);s.add(p,c);cap=[]
        for i in range(1,len(pts)-1):
            (x0,y0),(x,y),(x1,y1)=pts[i-1:i+2]
            if y<y0 and y<y1:
                d=snow;l=(x+(x0-x)*d/(y0-y)*1.,y+d);r=(x+(x1-x)*d/(y1-y),y+d);n=7;zig=[(r[0]+(l[0]-r[0])*k/n,y+d+(-d*.32 if k%2 else d*.16)) for k in range(1,n)]
                cap.append(Polygon([(x,y),r]+zig+[l]).buffer(0))
        s.add(U(cap).intersection(p),cs)
    rng([(-50,1900),(500,1250),(1000,1750),(1750,820),(2500,1700),(3150,1060),(3800,1750),(4500,1280),(5300,1800),(5700,1420),(6050,1700)],'#7fa8c9',330,'#ffffff')
    rng([(-50,2250),(700,1750),(1300,2200),(2300,1560),(3100,2200),(3900,1700),(4800,2250),(5500,1800),(6050,2150)],'#5b88ad',230,'#eef7fd');s.end()
    s.group('hills')
    hill=lambda y,a,ph,f:Polygon([(x,y+a*math.sin(x/f+ph)) for x in range(-20,W+61,40)]+[(W+40,H),(-20,H)])
    s.add(hill(2420,150,.4,900),'#9ccf6b');s.add(hill(2680,120,2.2,760),'#7dbd55');s.end()
    s.group('yurt');cx,yb,w,h=3000,3060,1700,560;yt=yb-h;R_=yt-560
    s.add(Point(cx,yb+18).buffer(1,32) if 0 else A.scale(circle(cx,yb+10,w*.56),1,.075,origin=(cx,yb+10)),'#5fa03f')
    wall=Polygon([(cx-w/2,yb),(cx-w*.52,yt),(cx+w*.52,yt),(cx+w/2,yb)]);rf=Polygon(bez((cx-w*.54,yt+14),(cx-w*.42,yt-300),(cx-w*.24,R_+70),(cx-w*.13,R_))+bez((cx+w*.13,R_),(cx+w*.24,R_+70),(cx+w*.42,yt-300),(cx+w*.54,yt+14)))
    s.add(wall,'#f7efe0');s.add(rf,'#fffaf0')
    for a in(-.36,-.19,.19,.36):
        s.add(LineString([(cx+a*w*1.42,yt+10),(cx+a*w*.36,R_+6)]).buffer(13).intersection(rf),'#c5202f')
    bd=B(cx-w*.56,yt-14,cx+w*.56,yt+150).intersection(U([wall,B(cx-w*.54,yt-14,cx+w*.54,yt+20)]));s.add(bd,'#c5202f');s.add(U([at(horn(118,leaf=False),cx-w*.5+(k+.5)*w/14,yt+144) for k in range(14)]).intersection(bd),'#fff1d6')
    s.add(B(cx-w*.52,yb-60,cx+w*.52,yb).intersection(wall),'#c5202f')
    dr=B(cx-190,yt+40,cx+190,yb);s.add(dr.buffer(26,join_style=2),'#8a4a1c');s.add(dr,'#b5651d')
    for sg in(-1,1):
        q=B(cx+(8 if sg>0 else -178),yt+66,cx+(178 if sg>0 else -8),yb-20);s.add(q,'#d9822b');s.add(at(U([horn(200,leaf=False),A.rotate(horn(200,leaf=False),180,origin=(0,0))]),cx+sg*93,(yt+66+yb-20)/2),'#fff1d6')
    s.add(A.scale(circle(cx,R_+6,w*.135),1,.34,origin=(cx,R_+6)),'#c5202f');s.add(A.scale(circle(cx,R_+2,w*.108),1,.32,origin=(cx,R_+2)),'#5b2a12');e=A.scale(circle(cx,R_+2,w*.108),1,.32,origin=(cx,R_+2))
    s.add(U([LineString([(cx+d-230,R_+2+75),(cx+d+230,R_+2-75)]).buffer(6) for d in(-55,0,55)]+[LineString([(cx+d+230,R_+2+75),(cx+d-230,R_+2-75)]).buffer(6) for d in(-55,0,55)]).intersection(e),'#f0a030');s.end()
    s.group('field');s.add(hill(3130,60,1.0,820),'#5fae46');s.end()
    s.group('tulips');T_=[]
    for k in range(34):
        x=60+k*180+random.uniform(-50,50);T_.append((x,3560+random.uniform(-90,60),random.uniform(520,760)*(1 if abs(x-3000)>900 else .62)))
    for x,y,h in sorted(T_,key=lambda q:q[1]):
        c=random.choice([('#ef3b46','#c5202f'),('#ffb02e','#ef8a17'),('#ff6f91','#d9486e'),('#ffd75e','#f0a030')]);tulip(s,x,y,h,*c,lean=random.uniform(-60,60))
    s.end()
    s.group('border');y=3500;s.add(B(0,y,W,H),'#b51f2e');s.add(B(0,y,W,y+26),'#ffc83d');s.add(B(0,H-34,W,H),'#ffc83d');n=16;p=W/n;yb=H-34
    s.add(U([at(horn(370),(k+.5)*p,yb-4) for k in range(n)]),'#fff1d6');s.add(U([at(A.rotate(horn(215,leaf=False),180,origin=(0,0)),k*p,y+30) for k in range(n+1)]),'#ffc83d');s.end();s.save('nooruz-spring-yurt.svg')
if __name__=="__main__":shyrdak();borders();nooruz()
