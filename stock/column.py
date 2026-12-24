from kit import *
LT,HV,MX=hx('4aa8ff'),hx('ff8a3a'),hx('b98af0');X0,X1=800,1080;TY=[250+82*i for i in range(8)];one=lambda v:(lambda t:v)
STH=hx('ff4336')
# liquid runs across each tray and drops through the downcomer
pts=[(1080,205),(1052,205),(1052,TY[0]-12)]
for i,y in enumerate(TY):
    r=i%2==0;a,b=(1040,826) if r else (840,1054)
    pts+=[(a,y-12),(b,y-12)]
    pts+=[(b,(TY[i+1]-12) if i<7 else 900)]
liq_=Flow([(rnd(pts,14),lambda t:mix(LT,HV,t),one(1),6,0)],520,52,3,.82)
V=[]
g=np.random.default_rng(12)
for i in range(9):
    x=846+i*24;V.append(Flow([([(x,880),(x,150)],lambda t:mix(HV,LT,t),one(0),9,0)],24,8,40+i,1.05))
top=Flow([(rnd([(940,150),(940,70),(1400,70),(1400,200)]),one(LT),one(0),9,1)],22,11,2)
con=Flow([(rnd([(1400,200),(1400,222),(1320,222),(1320,252),(1480,252),(1480,286),(1320,286),(1320,318),(1400,318),(1400,420)],14),one(LT),lambda t:sm(t*1.5),4,1)],60,12,2,.85)
ref=Flow([(rnd([(1340,470),(1340,560),(1170,560),(1170,205),(1080,205)]),one(LT),one(1),8,1)],78,13,2)
dis=Flow([(rnd([(1460,470),(1460,560),(1700,560)]),one(LT),one(1),8,1)],36,12,3)
feed=Flow([([(220,TY[3]-40),(800,TY[3]-40)],one(MX),one(1),8,1)],58,29,3)
bot=Flow([(rnd([(940,935),(940,1010),(1360,1010),(1360,900)]),one(HV),one(1),8,1)],56,28,4)
vap=Flow([(rnd([(1300,770),(1300,720),(1190,720),(1190,868),(1080,868)]),one(HV),one(0),9,1)],20,10,4)
prod=Flow([([(1480,860),(1700,860)],one(HV),one(1),8,1)],22,11,4)
def flask(c,x,y,k):
    c.new_path();c.move_to(x-20,y-90);c.line_to(x-20,y-30);c.line_to(x-74,y+62);c.curve_to(x-84,y+84,x-70,y+92,x-54,y+92);c.line_to(x+54,y+92);c.curve_to(x+70,y+92,x+84,y+84,x+74,y+62);c.line_to(x+20,y-30);c.line_to(x+20,y-90);c.close_path()
    c.save();c.set_source_rgb(*hx('0f2140'));c.fill_preserve();c.clip();c.rectangle(x-90,y+12,180,90);c.set_source_rgb(*mix(DARK,k,.85));c.fill();c.restore()
    c.new_path();c.move_to(x-20,y-90);c.line_to(x-20,y-30);c.line_to(x-74,y+62);c.curve_to(x-84,y+84,x-70,y+92,x-54,y+92);c.line_to(x+54,y+92);c.curve_to(x+70,y+92,x+84,y+84,x+74,y+62);c.line_to(x+20,y-30);c.line_to(x+20,y-90);c.close_path();c.set_line_width(9);c.set_source_rgb(*hx('dfe9f8'));c.stroke();flat(c,x-32,y-104,64,18,8,'dfe9f8')
def paint(c):
    for q in(top,ref,dis,feed,bot,vap,prod):q.pipe(c)
    rr(c,X0-26,128,X1-X0+52,824,130);c.set_source(lin(X0-26,0,X1+26,0,(0,hx('6d82aa')),(.2,hx('eef4ff')),(.7,hx('9fb4d8')),(1,hx('43557c'))));c.fill()
    rr(c,X0-6,148,X1-X0+12,784,110);c.set_source(lin(0,148,0,932,(0,mix(DARK,LT,.42)),(1,mix(DARK,HV,.42))));c.fill()
    for x,y in((X0-28,TY[3]-54.5),(X1-6,190.5),(X1-6,853.5)):c.rectangle(x,y,36,29);c.set_source_rgb(*mix(DARK,MX if x<900 else LT if y<500 else HV,.42));c.fill()
    c.save();rr(c,X0-6,148,X1-X0+12,784,110);c.clip();c.rectangle(X0-6,890,X1-X0+12,60);c.set_source_rgb(*mix(DARK,HV,.75));c.fill();c.restore()
    for i,y in enumerate(TY):
        r=i%2==0;a,b=(840,X1+6) if r else (X0-6,1040);k=mix(LT,HV,i/7)
        c.rectangle(a,y-24,b-a,24);c.set_source_rgb(*mix(DARK,k,.72));c.fill()
        c.set_source_rgb(*hx('eef4ff'))
        n=11;st=(b-a)/n
        for j in range(n):c.rectangle(a+j*st+3,y,st-6,7);c.fill()
        w=840 if r else 1034;c.rectangle(w,y-30,6,82 if i<7 else 60);c.set_source_rgb(*hx('cfdcf0'));c.fill()
    # condenser, drum, reboiler
    box(c,1280,184,240,156,24,'9fb4d8','43557c');flat(c,1294,198,212,128,14,'12355c')
    con.pipe(c,17)
    box(c,1270,400,260,90,45,'dfe9f8','53688f');flat(c,1284,414,232,62,31,DARK);c.save();rr(c,1284,414,232,62,31);c.clip();c.rectangle(1284,440,232,40);c.set_source_rgb(*mix(DARK,LT,.7));c.fill();c.restore()
    box(c,1220,752,280,160,60,'dfe9f8','53688f');flat(c,1236,768,248,128,46,mix(DARK,HV,.3));c.save();rr(c,1236,768,248,128,46);c.clip();c.rectangle(1236,816,248,90);c.set_source_rgb(*mix(DARK,HV,.7));c.fill();c.restore()
    flask(c,1780,540,LT);flask(c,1780,840,HV)
    box(c,60,TY[3]-180,170,280,40,'cdb4f5','4a3480');disc(c,122,TY[3]-54,20,LT);disc(c,164,TY[3]-30,24,HV)
AR=[(g.uniform(1300,1500),g.uniform(),g.uniform(.7,1.2)) for _ in range(14)];BU=[(g.uniform(1262,1460),g.uniform(),g.uniform(4,8)) for _ in range(40)];SP=[(g.uniform(812,1068),g.uniform(3,6)) for _ in range(30)]
def draw(c,f):
    for i,q in enumerate(V):q.beads(c,f*3+(i*.618)%1*.999)
    for i,y in enumerate(TY):                      # froth where the vapour breaks through
        r=i%2==0;a=846 if r else 806;k=mix(LT,HV,i/7)
        for j in range(16):
            u=(j*.618+i*.31+f*(14+j%3))%1;x=a+6+j*14.2;disc(c,x,y-4-u*28,2.5+4*u,mix(k,(1,1,1),.6),.8*(1-u))
    liq_.beads(c,f*4)
    for q,n in((top,4),(con,5),(ref,4),(dis,3),(feed,2),(bot,2),(vap,4),(prod,2)):q.beads(c,f*n)
    for x,p,s in AR:                               # cooling air
        u=(p+f*6)%1;y=182-u*70;line(c,[(x,y),(x+5*math.sin(u*9),y-26*s)],5,'8fd0ff',.7*math.sin(u*TAU/2)) if not 1380<x<1420 else None
    # heating coil
    z=.85+.15*math.sin(f*TAU*12);glow(c,1360,850,190,STH,.55*z)
    line(c,[(1500,872),(1275,872),(1262,858),(1275,844),(1440,844)],11,mix(hx('ff5a3a'),hx('ffc04d'),z*.6))
    for x,p,r in BU:
        u=(p+f*9)%1;disc(c,x,872-u*62,r*(.5+.5*u),mix(HV,(1,1,1),.5),.85*sm((1-u)*5))
if __name__=='__main__':main('distillation-column',lambda s:bg(s,'172744','080e1e',[(940,260,620,LT,.16),(1100,860,680,HV,.16)],paint),draw)
