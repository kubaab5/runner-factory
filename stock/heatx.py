from kit import *
HOT,WM,CO,TE=hx('ff4a3d'),hx('ffb066'),hx('2f8dff'),hx('b08cf0')
X0,X1,Y0,Y1=420,1500,320,760;TY=[Y0+44+i*(Y1-Y0-88)/6 for i in range(7)];one=lambda v:(lambda t:v)
tubes=[Flow([([(330,y),(1590,y)],lambda t:mix(HOT,WM,sm(t)),one(.8),7,0)],120,24,20+i) for i,y in enumerate(TY)]
hin=Flow([([(250,130),(250,300)],one(HOT),one(.8),11,0)],20,0,1);hout=Flow([([(1670,780),(1670,960)],one(WM),one(.8),11,0)],20,0,1)
BX=[X0+180*i for i in range(1,6)]
sp=[(1410,130),(1410,Y0+40)]
xs=[X1]+BX[::-1]+[X0];pts=[(1410,142),(1410,Y0+30),(1410,Y1-60)]
for i in range(1,6):
    xm=(xs[i]+xs[i+1])/2;lo=i%2==1
    pts+=[(xm,(Y1-52) if lo else (Y0+52)),(xm,(Y0+52) if lo else (Y1-52))]
pts=pts[:-1]+[(510,Y1-60),(510,960)] if 0 else pts
# five baffles: the stream ends at the top or bottom, the outlet follows it
end=pts[-1];pts+=[(end[0],Y0-180 if end[1]<540 else 960)]
shell=Flow([(rnd(pts,70),lambda t:mix(CO,TE,sm(t*1.05)),one(.55),lambda t:12+34*sm((t-.045)*12)*sm((1-t-.045)*12),0)],720,72,9,1.1)
def nozzle(c,x,y0,y1):
    c.rectangle(x-46,y0,92,y1-y0);c.set_source(lin(x-46,0,x+46,0,(0,hx('6d82aa')),(.3,hx('eef4ff')),(1,hx('53688f'))));c.fill();c.rectangle(x-30,y0,60,y1-y0);c.set_source_rgb(*DARK);c.fill()
    e=y0 if y0<300 else y1-22;box(c,x-66,e,132,22,6,'dfe9f8','6d82aa')
def paint(c):
    ox=end[0]
    nozzle(c,1410,130,Y0+10);nozzle(c,ox,130,Y0+10) if end[1]<540 else nozzle(c,ox,Y1-10,960)
    nozzle(c,250,130,Y0+30);nozzle(c,1670,Y1-30,960)
    # shell, channel heads
    rr(c,150,Y0-26,1620,Y1-Y0+52,150);c.set_source(lin(0,Y0-26,0,Y1+26,(0,hx('eef4ff')),(.5,hx('9fb4d8')),(1,hx('4a5f89'))));c.fill()
    rr(c,172,Y0-4,1576,Y1-Y0+8,130);c.set_source_rgb(*DARK);c.fill()
    for x in(250,1410,1670,ox):
        top=(x in(250,1410)) or (x==ox and end[1]<540)
        c.rectangle(x-30,(Y0-30) if top else (Y1-6),60,38);c.set_source_rgb(*DARK);c.fill()
    c.save();rr(c,172,Y0-4,1576,Y1-Y0+8,130);c.clip()
    c.rectangle(172,Y0-4,X0-172-30,Y1-Y0+8);c.set_source_rgb(*mix(DARK,HOT,.42));c.fill();c.rectangle(X1+30,Y0-4,300,Y1-Y0+8);c.set_source_rgb(*mix(DARK,WM,.42));c.fill()
    c.rectangle(X0-30,Y0-4,X1-X0+60,Y1-Y0+8);c.set_source(lin(X0,0,X1,0,(0,mix(DARK,TE,.42)),(1,mix(DARK,CO,.42))));c.fill();c.restore()
    for x,y0,y1,k in((250,130,Y0+34,HOT),(1670,Y1-34,960,WM),(1410,130,Y0,CO),(ox,130 if end[1]<540 else Y1,Y0 if end[1]<540 else 960,TE)):
        c.rectangle(x-30,y0,60,y1-y0+4);c.set_source_rgb(*mix(DARK,k,.42));c.fill()
    for x in(320,540,1380,1600) if 0 else(520,1290):box(c,x-46,Y1+22,92,150,8,'8fa4c8','33456b');box(c,x-86,Y1+168,172,22,6,'9fb4d8','43557c')
rg=np.random.default_rng(6);HD=[(rg.uniform(200,372),rg.uniform(Y0+20,Y1-20),rg.uniform(5,8.5),rg.uniform()) for _ in range(60)];HE=[(rg.uniform(1548,1722),rg.uniform(Y0+20,Y1-20),rg.uniform(5,8.5),rg.uniform()) for _ in range(60)]
def draw(c,f):
    shell.beads(c,f)
    for i,x in enumerate(BX):              # baffles alternate, cut at the bottom then at the top
        lo=(5-i)%2==1
        y0,y1=(Y0-4,Y1-96) if lo else (Y0+96,Y1+4)
        box(c,x-8,y0,16,y1-y0,3,'f4f8ff','7d92b8',True)
    for y,q in zip(TY,tubes):
        line(c,[(X0-30,y),(X1+30,y)],42,(0,0,0),.25,C.LINE_CAP_BUTT);line(c,[(X0-30,y),(X1+30,y)],34,'d4dff0',1,C.LINE_CAP_BUTT)
        c.rectangle(X0-30,y-13,X1-X0+60,26);c.set_source(lin(X0,0,X1,0,(0,mix(DARK,HOT,.45)),(1,mix(DARK,WM,.45))));c.fill()
    for D_,k in((HD,HOT),(HE,WM)):
        for x,y,r,p in D_:
            t=TAU*(f*2+p);X,Y=x+15*math.sin(t),y+13*math.cos(t*2 if p>.5 else t)
            if (X-250)**2/8500+(Y-540)**2/44000<1.25 or X>1500 and (X-1670)**2/8500+(Y-540)**2/44000<1.25:disc(c,X,Y,r,mix(k,(1,1,1),.42),.9)
    for q in tubes:q.beads(c,f*1.0)
    for x in(X0-30,X1+10):
        box(c,x,Y0-4,20,Y1-Y0+8,3,'f4f8ff','7d92b8',True)
        for y in TY:c.rectangle(x-1,y-13,22,26);c.set_source_rgb(*mix(DARK,HOT if x<900 else WM,.5));c.fill()
    hin.beads(c,f*40);hout.beads(c,f*40)
if __name__=='__main__':main('shell-and-tube-heat-exchanger',lambda s:bg(s,'132640','070f1e',[(300,540,640,HOT,.18),(1600,540,640,CO,.14)],paint),draw)
