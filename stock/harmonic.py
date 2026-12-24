from kit import *
m=12.;ZF,ZC=60,62;R0=ZF*m/2;RC=ZC*m/2;D=m;TURN=5
def tooth(c,r,th,h0,h1,w0,w1):
    ct,st=math.cos(th),math.sin(th)
    return [((r+a)*ct-b*st,(r+a)*st+b*ct) for a,b in((h0,-w0),((h0+h1)/2,-(w0+w1)/2*1.05),(h1,-w1),(h1,w1),((h0+h1)/2,(w0+w1)/2*1.05),(h0,w0))]
def fixed(c):
    c.new_path();c.arc(0,0,462,0,TAU);c.new_sub_path()
    pts=[]
    for j in range(ZC):                    # solid between the gaps; gap j sits at angle j
        th=(j+.5)*TAU/ZC;pts+=tooth(c,RC,th,11,-10,11.8,4.4)
    for i,q in enumerate(pts):c.move_to(*q) if i==0 else c.line_to(*q)
    c.close_path();c.set_fill_rule(C.FILL_RULE_EVEN_ODD)
    c.set_source(lin(0,-462,0,462,(0,hx('d6e2f5')),(.5,hx('8ea3c8')),(1,hx('4a5f89'))));c.fill_preserve();c.set_fill_rule(C.FILL_RULE_WINDING);c.set_line_width(1.6);c.set_source_rgba(*hx('22345a'),.8);c.stroke()
    for k in range(12):
        x,y=428*math.cos((k+.5)*TAU/12),428*math.sin((k+.5)*TAU/12);disc(c,x,y,13,'22345a');disc(c,x,y+1.5,9,'0b1730')
def gear(c,f):
    ph=f*TAU*TURN;ps=-ph*2/ZF
    w=lambda t:D*math.cos(2*(t-ph));v=lambda t:-D/2*math.sin(2*(t-ph))
    # flexible ring
    pts=[]
    for i in range(ZF):
        th=i*TAU/ZF+ps;r=R0+w(th);t=th+v(th)/R0;pts.append(tooth(c,r,t,-12,10.5,11.8,4.4))
    c.new_path();first=1
    for p in pts:
        for q in p:c.move_to(*q) if first else c.line_to(*q);first=0
    c.close_path();N_=180
    inner=[((R0-27+w(t))*math.cos(t+v(t)/R0),(R0-27+w(t))*math.sin(t+v(t)/R0)) for t in(np.arange(N_)*TAU/N_)]
    c.move_to(*inner[0]);[c.line_to(*q) for q in inner[1:]];c.close_path()
    c.set_fill_rule(C.FILL_RULE_EVEN_ODD);c.set_source(lin(0,-R0,0,R0,(0,hx('ffc46b')),(1,hx('d97a26'))));c.fill_preserve();c.set_fill_rule(C.FILL_RULE_WINDING);c.set_line_width(1.6);c.set_source_rgba(*hx('6b3508'),.8);c.stroke()
    for i in range(0,ZF,10):               # painted teeth make the slow creep visible
        c.new_path();[c.line_to(*q) for q in pts[i]];c.close_path();c.set_source_rgb(*hx('ff4f45'));c.fill()
        th=i*TAU/ZF+ps;rr_=R0+w(th)-18;t=th+v(th)/R0;disc(c,rr_*math.cos(t),rr_*math.sin(t),5,'ff4f45')
    # bearing balls between ring and cam: roll at about half speed
    nb=30
    for i in range(nb):
        t=i*TAU/nb+ph*(1/2)*(1 if 1 else 0);r=R0-46+w(t);t2=t+v(t)/R0;x,y=r*math.cos(t2),r*math.sin(t2)
        disc(c,x,y,16.5,'5b7098');disc(c,x,y,15,'c9d6ec');disc(c,x-4.5,y-5,5,'ffffff')
    # elliptical cam
    c.save();c.rotate(ph);c.new_path()
    for q in range(181):
        t=q*TAU/180;r=R0-64+D*math.cos(2*t);c.line_to(r*math.cos(t),r*math.sin(t))
    c.close_path();c.set_source(lin(-300,0,300,0,(0,hx('5aa9ff')),(.5,hx('2f6fd0')),(1,hx('5aa9ff'))));c.fill_preserve();c.set_line_width(5);c.set_source_rgb(*hx('bfe0ff'));c.stroke()
    line(c,[(-262,0),(-120,0)],7,'dff0ff',.9);line(c,[(262,0),(120,0)],7,'dff0ff',.9)
    for s in(-1,1):
        c.new_path();c.move_to(s*284,0);c.line_to(s*252,-17);c.line_to(s*252,17);c.close_path();c.set_source_rgb(*hx('dff0ff'));c.fill()
        c.new_path();c.arc(0,s*165,46,0,TAU);c.set_source_rgba(*hx('12305e'),.75);c.fill()
    c.restore()
    disc(c,0,0,86,'dfe9f8');disc(c,0,0,78,'8fa4c8');disc(c,0,0,46,'16294b')
    c.save();c.rotate(ph);flat(c,-9,-58,18,26,3,'16294b');c.restore()
IN=(1450,540,330);GX_,GY_=640,540
def paint(c):
    c.save();c.translate(GX_,GY_);disc(c,0,8,470,(0,0,0),.35);flat(c,-372,-372,744,744,372,'0b1730');fixed(c);c.restore()
    disc(c,IN[0],IN[1]+8,IN[2]+20,(0,0,0),.35);disc(c,*IN[:2],IN[2]+13,'dfe9f8');disc(c,*IN[:2],IN[2],'0b1730')
def draw(c,f):
    c.save();c.translate(GX_,GY_);gear(c,f);c.restore()
    # magnifier on the mesh at three o'clock
    fx,fy=GX_+362,GY_;z=4.1
    c.save();c.new_path();c.arc(*IN[:2],IN[2],0,TAU);c.clip();c.translate(*IN[:2]);c.scale(z,z);c.translate(-362,0);fixed(c);gear(c,f);c.restore()
    r=IN[2]/z;c.new_path();c.arc(fx,fy,r,0,TAU);c.set_line_width(7);c.set_source_rgb(*hx('eef4ff'));c.stroke()
    for s in(-1,1):line(c,[(fx+r*.25,fy+s*r*.97),(IN[0]-IN[2]*.42,IN[1]+s*(IN[2]+4)*.93)],4,'eef4ff',.7)
if __name__=='__main__':main('harmonic-drive-strain-wave-gear',lambda s:bg(s,'20284a','0a0d1c',[(640,540,760,hx('ff9a3a'),.16),(1450,540,620,hx('5aa9ff'),.2)],paint),draw)
