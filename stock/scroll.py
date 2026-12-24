from kit import *
A_=18.;AL=.56;OR=A_*(math.pi-2*AL);P0=2.2*math.pi;P1=7.35*math.pi;TURNS=10;LOW,HIG=hx('2f9bff'),hx('ff4336')
def pt(p,l):return A_*(math.cos(p)+l*math.sin(p)),A_*(math.sin(p)-l*math.cos(p))
def wall(c,orb,p1=P1):
    o=math.pi if orb else 0;q=np.linspace(P0+o*0+ (o if orb else 0)*0,p1,260)
    # orbiting wall is the fixed one turned by half a turn
    out=[pt(p,p+AL) for p in q];inn=[pt(p,p-AL) for p in q[::-1]]
    pts=out+inn;return [(-x,-y) for x,y in pts] if orb else pts
WF,WO=wall(0,0),wall(0,1)
def col(p):return mix(HIG,LOW,sm((p-P0-.6)/(P1-P0-math.pi*1.4)))
G=np.random.default_rng(3);DOT=[(G.uniform(.05,.95),G.uniform(.2,.8),G.uniform(4,6.4)) for _ in range(34)]
OUT=[(G.uniform(0,TAU),G.uniform(428,478),G.uniform(4,6.5)) for _ in range(60)]
def paint(c):
    c.translate(960,540);c.scale(.93,.93);c.translate(-960,-540)
    c.save();c.translate(960,540);disc(c,0,10,528,(0,0,0),.35)
    c.new_path();c.arc(0,0,520,0,TAU);c.set_source(lin(0,-520,0,520,(0,hx('eef4ff')),(.5,hx('9fb4d8')),(1,hx('43557c'))));c.fill()
    for k in range(8):
        t=(k+.5)*TAU/8;disc(c,503*math.cos(t),503*math.sin(t),9,'22345a')
    disc(c,0,0,486,mix(DARK,LOW,.42));c.restore()
    for s in(-1,1):                       # suction ports
        x=960+s*560;c.rectangle(min(x,960+s*478),500,abs(x-960-s*478)+150 if s>0 else abs(x-960-s*478),80) if 0 else None
    for x0,x1 in((250,490),(1430,1670)):
        c.rectangle(x0,478,x1-x0,124);c.set_source(lin(0,478,0,602,(0,hx('eef4ff')),(1,hx('5b7098'))));c.fill();c.rectangle(x0,500,x1-x0+ (0),80);c.set_source_rgb(*mix(DARK,LOW,.42));c.fill()
    for x in(232,1652):box(c,x,456,36,168,6,'dfe9f8','6d82aa')
    c.rectangle(470,500,40,80);c.set_source_rgb(*mix(DARK,LOW,.42));c.fill();c.rectangle(1410,500,40,80);c.fill()
IA=[Flow([([(262,540),(500,540)],lambda t:LOW,lambda t:.2,27,0)],22,0,5),Flow([([(1658,540),(1420,540)],lambda t:LOW,lambda t:.2,27,0)],22,0,6)]
def draw(c,f):
    c.translate(960,540);c.scale(.93,.93);c.translate(-960,-540)
    th=-f*TAU*TURNS;dx,dy=OR*math.cos(th),OR*math.sin(th)
    for q in IA:q.beads(c,f*66)
    c.save();c.translate(960,540)
    for t,r,s in OUT:
        a=t+.10*math.sin(TAU*(f*3)+t*5);disc(c,r*math.cos(a),r*math.sin(a),s,mix(LOW,(1,1,1),.42),.9)
    disc(c,0,0,206,mix(DARK,HIG,.72))
    dots=[]
    for fam in(0,1):
        base=th+(1.5*math.pi if fam==0 else .5*math.pi);lo=P0+(TAU if fam==0 else math.pi);hi=P1+(math.pi if fam==0 else 0);k0=math.floor((lo-2*TAU-base)/TAU)
        for k in range(k0,k0+8):
            pc=base+k*TAU;a,b=max(pc,lo),min(pc+TAU,hi)
            if b-a<.15:continue
            def edge(p,g):
                nd=math.sin(p)*dx-math.cos(p)*dy
                if fam==0:l0,l1=p-TAU+AL,p-math.pi-AL+nd/A_
                else:l0,l1=p-math.pi+AL+nd/A_,p-AL
                return pt(p,l0+(l1-l0)*g)
            z=min(1,max(0,(pc-lo)/(hi-lo-TAU)))
            q=np.linspace(a,b,70);cc=mix(HIG,LOW,z**.8)
            c.new_path();[c.line_to(*edge(p,-.02)) for p in q];[c.line_to(*edge(p,1.02)) for p in q[::-1]];c.close_path();c.set_source_rgb(*mix(DARK,cc,.42+.3*(1-z)));c.fill()
            for s,g,r in DOT:
                p=pc+TAU*s
                if a<p<b:dots.append((*edge(p,g),r,mix(cc,(1,1,1),.42),sm((p-lo)/.5)))
    for x,y,r,k,al in dots:disc(c,x,y,r,k,.95*al)
    disc(c,0,0,30,mix(DARK,HIG,.25));c.new_path();c.arc(0,0,30,0,TAU);c.set_line_width(5);c.set_source_rgb(*hx('ffd0c8'));c.stroke()
    for W_,ox,oy,a,b,e in((WF,0,0,'eef4ff','8094ba','2a3b5f'),(WO,dx,dy,'ffd48a','d9852b','6b3a08')):
        c.new_path();[c.line_to(x+ox,y+oy) for x,y in W_];c.close_path();c.set_line_join(C.LINE_JOIN_ROUND);c.set_source(lin(0,-430,0,430,(0,hx(a)),(1,hx(b))));c.fill_preserve();c.set_line_width(2.4);c.set_source_rgba(*hx(e),.85);c.stroke()
    c.restore()
if __name__=='__main__':main('scroll-compressor',lambda s:bg(s,'14304a','071220',[(960,540,900,hx('2f9bff'),.22)],paint),draw)
