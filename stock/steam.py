from kit import *
WAT,STM,WET,CW,CH=hx('3f9dff'),hx('ff6a4a'),hx('ffc08a'),hx('36d0c4'),hx('8ff0dc')
ys=np.linspace(640,330,6);co=[];L=True
for y in ys:
    a,b=(230,470) if L else (470,230);co+=[(a,y),(b,y)];L=not L
one=lambda v:(lambda t:v)
main_=Flow([
 (rnd([(700,880),(110,880),(110,640),(230,640)]),one(WAT),one(1),8,1),
 (rnd(co),lambda t:mix(WAT,STM,sm(t*1.15)),lambda t:max(0,1-max(0,t-.25)*1.7),9,1),
 (rnd([(230,330),(150,330),(150,150),(832,150),(832,340)]),one(STM),one(0),9,1),
 ([(832,340),(838,400)],one(STM),one(0),10,0),
 ([(838,400),(1140,400)],lambda t:mix(STM,WET,t),one(0),lambda t:26+88*t,0),
 (rnd([(1140,400),(1150,430),(1150,640)],60),one(WET),one(0),44,0),
 ([(1150,640),(1150,804)],lambda t:mix(WET,WAT,sm(t*1.3-.2)),lambda t:sm(t*1.4-.3),lambda t:44+70*sm(t*2),0),
 (rnd([(1150,804),(1150,880),(700,880)]),one(WAT),one(1),8,1)],440,55)
cool=Flow([
 (rnd([(1540,800),(1420,800),(1420,752),(1300,752)],24),one(CW),one(1),7,1),
 (rnd([(1300,752),(1010,752),(1010,694),(1300,694)],28),lambda t:mix(CW,CH,t),one(1),7,1),
 (rnd([(1300,694),(1480,694),(1480,640),(1590,640)],24),one(CH),one(1),7,1)],150,30,7,.85)
STG=[(850,66),(896,78),(942,91),(988,104),(1034,117),(1080,130)]
def case(c,g=0):
    c.new_path();c.move_to(800-g,400-62-g);c.line_to(1110,400-146-g);c.line_to(1200+g,400-146-g);c.line_to(1200+g,400+146+g);c.line_to(1110-10,400+146+g);c.line_to(800-g,400+62+g);c.close_path()
def tower(c,g=0):
    c.new_path();c.move_to(1520-g,850);c.curve_to(1580-g,740,1590-g,680,1572-g,560);c.line_to(1748+g,560);c.curve_to(1730+g,680,1740+g,740,1800+g,850);c.close_path()
def paint(c):
    box(c,174,268,352,570,26,'5a6f98','2b3b60');flat(c,196,290,308,526,14,'1a1420')
    c.set_source(lin(0,820,0,300,(0,hx('ff7a2a'),.55),(1,hx('ff7a2a'),0)));c.rectangle(196,290,308,526);c.fill()
    box(c,300,206,70,64,8,'5a6f98','2b3b60') if 0 else None
    # condenser vessel and exhaust hood
    box(c,1000,612,300,212,34,'c3d2ea','53688f');flat(c,1016,628,268,180,22,DARK)
    c.rectangle(1092,540,116,100);c.set_source(lin(1092,0,1208,0,(0,hx('8fa4c8')),(.3,hx('d3dff2')),(1,hx('53688f'))));c.fill();c.rectangle(1104,540,92,100);c.set_source_rgb(*DARK);c.fill()
    c.set_source(lin(0,776,0,808,(0,WAT,.35),(1,WAT,.7)));rr(c,1016,772,268,36,18);c.fill()
    main_.pipe(c);cool.pipe(c,24)
    case(c,15);c.set_source(lin(0,240,0,560,(0,hx('dfe9f8')),(.5,hx('8fa4c8')),(1,hx('43557c'))));c.fill();case(c);c.set_source_rgb(*DARK);c.fill()
    c.rectangle(1106,530,88,30);c.fill();c.rectangle(817,316,30,26);c.set_source_rgb(*mix(DARK,STM,.42));c.fill()
    case(c);c.set_source(lin(800,0,1200,0,(0,STM,.4),(1,WET,.12)));c.fill()
    # generator
    box(c,1290,300,220,200,22,'9fb4d8','43557c');flat(c,1310,320,180,160,12,DARK)
    for y in(320,452):
        for i in range(6):box(c,1322+i*27,y,20,28,4,'ffc46b','b86a1e')
    for x in(1310,1440):box(c,x,500,50,26,4,'5a6f98','2b3b60')
    tower(c,8);c.set_source(lin(1510,0,1810,0,(0,hx('7f93b8')),(.35,hx('e6eefb')),(1,hx('4b5f88'))));c.fill();tower(c);c.set_source_rgb(*hx('14264a'));c.fill()
    c.save();tower(c);c.clip();c.rectangle(1500,800,320,60);c.set_source(lin(0,800,0,850,(0,CW,.5),(1,CW,.85)));c.fill();c.restore()
    box(c,1500,846,320,18,8,'9fb4d8','43557c');line(c,[(1590,640),(1735,640)],13,'c4d3ea');line(c,[(1590,640),(1735,640)],7,'1f6d70')
WIRE=resample(rnd([(1400,300),(1400,240),(1662,240)],30))
g=np.random.default_rng(3);FL=[(g.uniform(225,475),g.uniform(),g.uniform(.7,1.3)) for _ in range(46)];DR=[(g.uniform(1600,1725),g.uniform()) for _ in range(46)];PU=[(g.uniform(1600,1720),g.uniform(),g.uniform(.8,1.3)) for _ in range(16)]
def draw(c,f):
    for x,p,s in FL:      # flames
        u=(p+f*12)%1;y=812-u*190*s;r=(26*(1-u)+3)*s
        c.save();c.rectangle(196,290,308,526);c.clip();glow(c,x+10*math.sin(u*7+p*20),y,r*2.5,mix(hx('ffd34d'),hx('ff3b1f'),u),.95*(1-u));c.restore()
    glow(c,350,800,240,hx('ff9a3a'),.34+.05*math.sin(f*TAU*24))
    main_.beads(c,f)
    # rotor
    box(c,770,386,530,28,8,'f0f5ff','6d82aa')
    a=f*TAU*18
    for k,(x,R) in enumerate(STG):
        for z,s in sorted((math.cos(a+k*.4+q*TAU/9),math.sin(a+k*.4+q*TAU/9)) for q in range(9)):
            if z<-.2:continue
            l=.45+.55*(z+.2)/1.2
            line(c,[(x-5,400+s*20),(x+6,400+s*R)],9,tuple(v*l for v in hx('e8f0fd')))
        box(c,x-10,374,20,52,5,'ffffff','7489b0')
    # generator rotor
    rr(c,1322,358,156,84,10);c.set_source(lin(0,358,0,442,(0,hx('d9e4f5')),(1,hx('5b7098'))));c.fill()
    for q in range(8):
        z,s=math.cos(a+q*TAU/8),math.sin(a+q*TAU/8)
        if z>0:line(c,[(1328,400+s*38),(1472,400+s*38)],3+7*z,'d98a34' if q%2 else '3c5282',.9)
    # electricity
    line(c,WIRE[::3],7,'c4d3ea')
    for q in range(5):
        i=int(((q/5+f*8)%1)*(len(WIRE)-1));glow(c,*WIRE[i],26,hx('ffe066'),.9);disc(c,*WIRE[i],6,'fff3b0')
    bulb(c,1690,190,1)
    # pump
    disc(c,700,880,52,'c4d3ea');disc(c,700,880,42,'14264a')
    for q in range(6):
        t=-f*TAU*10+q*TAU/6;line(c,[(700+10*math.cos(t),880+10*math.sin(t)),(700+27*math.cos(t+.35),880+27*math.sin(t+.35)),(700+37*math.cos(t+.8),880+37*math.sin(t+.8))],8,'e8f0fd')
    disc(c,700,880,12,'ffc46b')
    cool.beads(c,f)
    for x,p in DR:
        u=(p+f*10)%1;disc(c,x,650+u*150,3.6,CH,.85)
    for x,p,s in PU:
        u=(p+f*2)%1;glow(c,1660+(x-1660)*(1+u*.4)+14*u,600-u*120,(70+80*u)*s,hx('ffffff'),.30*math.sin(u*TAU/2))
if __name__=='__main__':main('steam-power-plant-cycle',lambda s:bg(s,'10233f','070f1e',[(350,600,640,hx('ff7a2a'),.22),(1660,700,620,hx('36d0c4'),.16)],paint),draw)
