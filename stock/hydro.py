from kit import *
HI,LO=hx('ff4f45'),hx('3a9bff');one=lambda v:(lambda t:v)
def tri(f):  # piston 0..1 : out, dwell, back, dwell ; returns pos, spool (-1 left: P->A)
    f%=1;d=.04;h=.5-d
    e=lambda t:(lambda r:t*t/(2*r*(1-r)) if t<r else (t-r/2)/(1-r) if t<1-r else 1-(1-t)**2/(2*r*(1-r)))(.06)
    if f<h:x=e(f/h)
    elif f<.5:x=1
    elif f<.5+h:x=1-e((f-.5)/h)
    else:x=0
    w=.035;s=0
    for k in(-1,0,1):
        s+= -(sm((f-k+w/2)/w)-sm((f-k-.5+d/2+w/2)/w))*2 if 0 else 0
    p=(f+d/2)%1
    s=-1+2*sm((p-.5+w/2)/w)+(-2*sm((p-1+w/2)/w))+( -2*sm((p+w/2)/w)+2 if 0 else 0)
    if p<w/2:s=1-2*sm((p+w/2)/w)
    return x,s
PX,PY=960,745
P=Flow([([(PX,686),(PX,590)],one(HI),one(1),9,1)],14,14 if 0 else 0,2)
def col(q):return lambda t:q
A=Flow([(rnd([(850,470),(850,380),(300,380),(300,290)]),col(HI),one(1),9,1)],62,0,5)
B=Flow([(rnd([(1070,470),(1070,380),(900,380),(900,290)]),col(LO),one(1),9,1)],27,0,6)
T1=Flow([([(740,590),(740,900)],col(LO),one(1),9,1)],26,0,8);T2=Flow([([(1180,590),(1180,900)],col(LO),one(1),9,1)],26,0,9)
S=Flow([([(PX,960),(PX,802)],col(LO),one(1),9,1)],14,0,3)
def gear(c,x,y,a,n=10,ro=54,ri=39):
    c.new_path()
    for i in range(n):
        t=a+i*TAU/n;w=TAU/n
        for q,r in((-.27,ri),(-.20,46),(-.09,ro),(.09,ro),(.20,46),(.27,ri)):c.line_to(x+r*math.cos(t+q*w),y+r*math.sin(t+q*w))
    c.close_path();c.set_source(lin(0,y-57,0,y+57,(0,hx('f4f8ff')),(1,hx('7d92b8'))));c.fill();disc(c,x,y,17,'33456b');disc(c,x,y,8,'c4d3ea')
def paint(c):
    box(c,560,880,800,140,22,'9fb4d8','43557c');flat(c,576,890,768,116,12,DARK)
    c.rectangle(576,924,768,82);c.set_source(lin(0,924,0,1006,(0,LO,.45),(1,LO,.75)));c.fill()
    for q in(P,A,B,T1,T2,S):q.pipe(c)
    # valve body
    box(c,640,452,640,156,20,'c3d2ea','53688f')
    for x in(740,850,960,1070,1180):
        c.rectangle(x-26,452,52,156) if 0 else None
    flat(c,664,496,592,68,6,DARK)
    # pump housing
    for w,q in((14,'c4d3ea'),(0,None)):
        c.new_path();c.arc(PX-48,PY,62+w,0,TAU);c.new_sub_path();c.arc(PX+48,PY,62+w,0,TAU)
        c.set_source_rgb(*(hx(q) if q else DARK));c.fill()
    c.rectangle(PX-15,680,30,40);c.fill();c.rectangle(PX-15,770,30,44);c.fill()
    # cylinder
    box(c,240,140,720,160,18,'dfe9f8','6d82aa');flat(c,262,162,676,116,6,DARK)
    # track
    box(c,1000,304,860,16,8,'9fb4d8','43557c')
    for i in range(22):line(c,[(1020+i*38,322),(1006+i*38,340)],4,'53688f')
R=np.random.default_rng(2);G=[(R.uniform(),R.uniform(.08,.92),R.uniform(4.5,7)) for _ in range(120)];TK=[(R.uniform(590,1330),R.uniform(936,996),R.uniform(3,6),R.uniform()) for _ in range(60)]
def draw(c,f):
    x,s=tri(f);ca=mix(HI,LO,(s+1)/2);cb=mix(LO,HI,(s+1)/2)
    # tint of the working lines follows pressure
    for q,k in((A,ca),(B,cb)):
        line(c,q.S[0],29,mix(DARK,k,.42),1,C.LINE_CAP_BUTT)
    adv=f*168
    P.beads(c,adv);S.beads(c,adv)
    d=x*88;A.beads(c,d,ca);B.beads(c,-d,cb)
    fr=1 if 0 else 0
    T=[0,0]
    q=TF[int(round(f*N))%N];T1.beads(c,q[0]);T2.beads(c,q[1])
    # cylinder
    xp=330+x*540
    for x0,x1,k,flip in((262,xp-28,ca,0),(xp+28,938,cb,1)):
        c.rectangle(x0,162,x1-x0,116);c.set_source_rgba(*mix(DARK,k,.55),1);c.fill()
        c.save();c.rectangle(x0,162,x1-x0,116);c.clip()
        for u,v,r in G:          # oil keeps its place relative to the moving piston
            X=(xp-28-u*620) if not flip else (xp+28+u*620)
            if x0+4<X<x1-4:disc(c,X,162+116*v,r,mix(k,(1,1,1),.42),.9)
        c.restore()
    c.rectangle(xp+20,200,xp+690-xp-20,40);c.set_source(lin(0,200,0,240,(0,hx('ffffff')),(.4,hx('c9d6ec')),(1,hx('6d82aa'))));c.fill()
    box(c,xp-28,164,56,112,6,'f4f8ff','7d92b8')
    for k in(-14,8):c.rectangle(xp+k,164,6,112);c.set_source_rgb(*hx('33456b'));c.fill()
    box(c,936,178,40,84,8,'dfe9f8','53688f')
    X=xp+690;box(c,X-8,186,24,68,6,'dfe9f8','53688f')          # load
    box(c,X+16,150,190,130,12,'ffc46b','c77a22')
    line(c,[(X+34,168),(X+188,262)],9,'a35f16');line(c,[(X+188,168),(X+34,262)],9,'a35f16')
    rr(c,X+22,156,178,118,8);c.set_line_width(9);c.set_source_rgb(*hx('a35f16'));c.stroke()
    for wx in(X+52,X+170):
        disc(c,wx,288,17,'33456b');t=x*540/17
        line(c,[(wx-12*math.cos(t),288-12*math.sin(t)),(wx+12*math.cos(t),288+12*math.sin(t))],4,'c4d3ea')
    # spool: chambers T | P | T, lands ride over ports A and B
    o=s*44
    c.save();rr(c,664,496,592,68,6);c.clip()
    for a,b,k in((664,850+o,LO),(850+o,1070+o,HI),(1070+o,1256,LO)):
        c.rectangle(a,496,b-a,68);c.set_source_rgb(*mix(DARK,k,.62));c.fill()
    c.restore()
    for px,k,up in((740,LO,0),(850,ca,1),(960,HI,0),(1070,cb,1),(1180,LO,0)):
        c.rectangle(px-15,452 if up else 562,30,46);c.set_source_rgb(*mix(DARK,k,.62));c.fill()
    n=26
    for i in range(n):             # oil passing through the open edges
        u=(i/n+f*24)%1;v=((i*.618)%1-.5)*16
        side=1 if s>0 else -1;a=abs(s)
        if a<.3:continue
        # P -> pressurised port, other port -> tank
        px=1070 if side>0 else 850;tx=740 if side>0 else 1180;ox=850 if side>0 else 1070
        for pth,k in((((960,590),(960,530),(px-side*10,530),(px-side*8,455)),HI),(((ox-side*8,455),(ox-side*10,530),(tx,530),(tx,600)),LO)):
            l=[math.dist(pth[j],pth[j+1]) for j in range(3)];w=u*sum(l);j=0
            while j<2 and w>l[j]:w-=l[j];j+=1
            e=w/l[j];disc(c,pth[j][0]+(pth[j+1][0]-pth[j][0])*e+(v*.5 if j!=1 else 0),pth[j][1]+(pth[j+1][1]-pth[j][1])*e+(v if j==1 else 0),5.6,mix(k,(1,1,1),.42),a)
    box(c,600+o,520,720,20,6,'f4f8ff','7d92b8')
    for lx in(850,1070):box(c,lx+o-(24 if lx in(850,1070) else 14),498,48 if lx in(850,1070) else 28,64,4,'f4f8ff','7d92b8')
    for ex,dr in((560,1),(1280,-1)):  # solenoids
        on=(s<-.3) if dr==1 else (s>.3)
        box(c,ex,478,80,104,12,'ffd98a' if on else '7d92b8','c77a22' if on else '43557c')
        for k in range(5):line(c,[(ex+14+k*13,490),(ex+14+k*13,570)],4,'33456b',.6)
        if on:glow(c,ex+40,530,110,hx('ffc46b'),.45)
    # pump gears + oil carried around the outside
    a=f*TAU*15;gear(c,PX-48,PY,a);gear(c,PX+48,PY,-a+TAU/20)
    for sgn in(-1,1):
        for i in range(10):
            t=TAU/4+(((i+.5)/10*TAU+f*TAU*15)%TAU)          # bottom -> outside -> top
            if t-TAU/4<TAU*.5:
                k=mix(LO,HI,sm((t-TAU/4)/(TAU/2)));disc(c,PX+sgn*(48-52*math.cos(t)*-1 if 0 else 48+52*abs(math.cos(t))),PY+52*math.sin(t),5.2,mix(k,(1,1,1),.42))
    for X_,Y_,r,p in TK:disc(c,X_+12*math.sin(TAU*(f*2+p)),Y_+5*math.sin(TAU*(f*3+p*3)),r,mix(LO,(1,1,1),.42),.75)
TF=[];q=[0.,0.]
for i in range(N):
    TF.append(tuple(q));_,s=tri(i/N);w=(s+1)/2;q[0]+=170/N*w;q[1]+=170/N*(1-w)
# whole beads per loop, so the clip repeats without a jump
k0,k1=round(q[0]/26)*26/q[0],round(q[1]/26)*26/q[1];TF=[(a*k0,b*k1) for a,b in TF]
if __name__=='__main__':main('hydraulic-system',lambda s:bg(s,'1b2740','0a101d',[(600,220,700,hx('ff4f45'),.14),(960,900,800,hx('3a9bff'),.2)],paint),draw)
