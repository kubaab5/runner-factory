from kit import *
W1_,W2_=hx('2f8fe8'),hx('1b5fb0');WL,TL=350,800;one=lambda v:(lambda t:v)
PEN=rnd([(724,560),(900,560),(1110,850),(1240,850)],90)
main_=Flow([(PEN,one(hx('58b4ff')),one(.7),24,0)],96,24,3,1.35)
dr=Flow([(rnd([(1310,880),(1310,960),(1440,985),(1640,930),(1960,890)],110),lambda t:mix(hx('58b4ff'),hx('8fd0ff'),t),one(.5),lambda t:18+34*t,0)],90,30,4,1.25)
inn=[Flow([(rnd([(-40,y),(420,y),(640,560+(y-600)*.12),(780,560+(y-600)*.08)],160),one(hx('58b4ff')),one(.3),lambda t,q=q:26*(1-t)+4,0)],22,11,30+i,1.3) for i,(y,q) in enumerate(((430,0),(520,0),(620,0),(730,0)))]
def water(c,x0,x1,yl,f,a,k0,k1,yb):
    c.new_path();c.move_to(x0,yb)
    for q in range(81):
        x=x0+(x1-x0)*q/80;c.line_to(x,yl+a*math.sin(x/70+TAU*f*4)+a*.5*math.sin(x/31-TAU*f*6))
    c.line_to(x1,yb);c.close_path();c.set_source(lin(0,yl,0,yb,(0,k0),(1,k1)));c.fill()
def poly(c,p):c.new_path();[c.line_to(*q) for q in p];c.close_path()
def rock(c):
    poly(c,[(0,900),(720,900),(720,940),(1100,950),(1530,950),(1570,1050),(1920,1010),(1920,1080),(0,1080)]);c.set_source(lin(0,900,0,1080,(0,hx('6b5545')),(1,hx('3a2d26'))));c.fill()
def paint(c):
    disc(c,1500,170,58,'fff3c4');glow(c,1500,170,320,hx('fff0b0'),.6)
    for p,a,b in(([(0,360),(180,180),(330,300),(520,130),(760,330),(900,240),(1130,420),(1330,280),(1560,460),(1750,330),(1920,430),(1920,900),(0,900)],'a9c6e3','cfe2f2'),([(0,430),(240,300),(470,400),(700,300),(1000,480),(1260,400),(1500,560),(1700,470),(1920,560),(1920,900),(0,900)],'6f9a86','9cc0a4')):
        poly(c,p);c.set_source(lin(0,150,0,800,(0,hx(a)),(1,hx(b))));c.fill()
    # pylon on the hill
    for bx,by,s in((1590,520,1.),(1830,512,.8)):
        q=lambda x,y:(bx+x*s,by+y*s)
        for a,b in(((-30,0),(0,-260)),((30,0),(0,-260)),((-24,-50),(20,-90)),((24,-50),(-20,-90)),((-16,-130),(12,-160)),((16,-130),(-12,-160)),((-62,-200),(62,-200)),((-62,-200),(0,-232)),((62,-200),(0,-232))):line(c,[q(*a),q(*b)],5*s,'3d4d68')
    rock(c)
def front(c):
    # dam body
    poly(c,[(716,250),(800,250),(812,330),(1090,900),(1090,960),(716,940)]);c.set_source(lin(716,0,1090,0,(0,hx('e3e6ea')),(1,hx('9aa3b0'))));c.fill()
    for i in range(7):
        y=330+i*88;x=812+max(0,(y-330))*.488;line(c,[(720,y),(x-4,y)],2.5,'7d8794',.55)
    box(c,700,236,116,24,5,'f4f6f9','aab2be')
    for i in range(5):line(c,[(712+i*23,236),(712+i*23,214)],4,'5b6678')
    line(c,[(708,214),(808,214)],5,'5b6678')
    # powerhouse
    flat(c,1090,610,440,360,6,'cfd6e0');c.rectangle(1090,610,440,360);c.set_source(lin(0,610,0,970,(0,hx('dfe5ee')),(1,hx('93a0b4'))));c.fill()
    flat(c,1112,636,396,176,8,'2a3a58');box(c,1076,590,468,28,5,'5b6f92','34466a')
    for i in range(2):flat(c,1128+i*0 if i==0 else 1450,652,42,60,4,'ffe9a8',.9)
    # penstock, casing, draft tube
    for w,k in((92,'5b6f92'),(72,'123a6b')):line(c,PEN[::2],w,k,1,C.LINE_CAP_BUTT)
    flat(c,1200,800,220,112,40,'5b6f92');flat(c,1212,812,196,88,32,'123a6b')
    c.rectangle(1150,814,75,72);c.set_source_rgb(*hx('123a6b'));c.fill();c.rectangle(1150,804,55,10);c.rectangle(1150,886,55,10);c.set_source_rgb(*hx('5b6f92'));c.fill()
    for w,k in((112,'5b6f92'),(92,'123a6b')):line(c,rnd([(1310,880),(1310,960),(1440,985),(1560,955)],100),w,k,1,C.LINE_CAP_BUTT)
    c.rectangle(1264,870,92,40);c.set_source_rgb(*hx('123a6b'));c.fill()
    # trash rack
    for i in range(7):line(c,[(706,512+i*16),(722,512+i*16)],5,'44526b')
    line(c,[(712,504),(712,616)],6,'44526b')
    # generator housing
    box(c,1212,660,196,120,14,'ffc46b','c77a22');flat(c,1230,678,160,84,8,'3a2410')
FR=None
WR=resample(rnd([(1310,600),(1310,560),(1400,470),(1528,320),(1590,322),(1700,350),(1780,352),(1830,352),(1980,340)],60))
def draw(c,f):
    water(c,-10,740,WL,f,5,mix(W1_,(1,1,1),.15),hx('0f4488'),905)
    water(c,1530,1930,TL,f+.3,5,mix(W1_,(1,1,1),.2),hx('124f96'),1090);poly(c,[(1530,1046),(1570,1050),(1920,1010),(1920,1080),(1530,1080)]);c.set_source_rgb(*hx('46372d'));c.fill()
    for q in inn:q.beads(c,f)
    c.save();c.identity_matrix();c.set_source_surface(FRONT(c));c.paint();c.restore()
    main_.beads(c,f*3);dr.beads(c,f*2)
    a=f*TAU*14
    # shaft
    c.rectangle(1300,770,20,60);c.set_source(lin(1300,0,1320,0,(0,hx('8fa1bd')),(.4,hx('ffffff')),(1,hx('6d82aa'))));c.fill()
    for q in range(12):                       # generator rotor poles
        z,s=math.cos(a+q*TAU/12),math.sin(a+q*TAU/12)
        if z>0:box(c,1310+s*58-9*z-1,692,18*z+2,56,3,'ffe0a0' if q%2 else 'e8874a','a85c1a' if q%2 else '8a3d18')
    for x in(1232,1376):
        for j in range(4):flat(c,x,684+j*19,12,14,3,'ffb347')
    for q in range(11):                       # runner blades
        z,s=math.cos(a+q*TAU/11),math.sin(a+q*TAU/11)
        if z>-.1:
            x=1310+s*66;line(c,[(x,824),(x-10*z+s*-6,856),(1310+s*44,888)],10,tuple(v*(.6+.4*max(0,z)) for v in hx('eef4ff')))
    box(c,1238,816,144,12,6,'ffffff','8fa1bd');box(c,1262,884,96,10,5,'ffffff','8fa1bd')
    line(c,WR[::4],4,'2b374d')
    for q in range(8):
        i=int(((q/8+f*9)%1)*(len(WR)-1));glow(c,*WR[i],30,hx('ffcc33'),1);disc(c,*WR[i],6.5,'fff3b0')
    for i,(x,y,s) in enumerate(((300,120,1.1),(980,90,.8),(1750,110,.9))):
        X=x+30*math.sin(TAU*f+i*2)
        for dx,dy,r in((-60,8,30),(-20,-12,42),(30,-4,36),(68,10,26),(0,14,34)):disc(c,X+dx*s,y+dy*s,r*s,'f3f9fe')
CACHE={}
def FRONT(c):
    sc=c.get_matrix()[0] if c.get_matrix()[0]>1.01 else (2 if c.get_target().get_width()>2000 else 1)
    if sc not in CACHE:
        s=C.ImageSurface(C.FORMAT_ARGB32,int(W*sc),int(H*sc));k=C.Context(s);k.scale(sc,sc);front(k);CACHE[sc]=s
    return CACHE[sc]
if __name__=='__main__':main('hydroelectric-dam-cross-section',lambda s:bg(s,'5fa8e0','d5ecfa',[],paint),draw)
