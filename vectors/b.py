from e import *
import colorsys
def icons():
    W,H=6000,4300;s=S(W,H,'#ffffff');K='#16324f';Ac='#18b7a0';Sb=Font(fp('Inter-SemiBold.*'));w=13
    ln=lambda *p,c=0:LineString(p+((p[0],) if c else ())).buffer(w/2,join_style=1)
    ar=lambda x,y,r,a,b:LineString([(x+r*math.cos(math.radians(t)),y+r*math.sin(math.radians(t))) for t in np.linspace(a,b,60)]).buffer(w/2)
    o=lambda g:g.buffer(w/2).difference(g.buffer(-w/2));ci=lambda x,y,r:o(circle(x,y,r));bx=lambda x0,y0,x1,y1,r=14:o(rr(x0,y0,x1,y1,r))
    sh=lambda k=1:Polygon([(0,-150*k)]+bez((0,-150*k),(45*k,-118*k),(85*k,-108*k),(125*k,-108*k),n=14)+bez((125*k,-108*k),(130*k,20*k),(90*k,100*k),(0,150*k),n=24)+bez((0,150*k),(-90*k,100*k),(-130*k,20*k),(-125*k,-108*k),n=24)+bez((-125*k,-108*k),(-85*k,-108*k),(-45*k,-118*k),(0,-150*k),n=14)).buffer(0)
    lock=lambda x,y,k:(U([o(rr(x-60*k,y-10*k,x+60*k,y+80*k,12*k)),ar(x,y-20*k,38*k,180,360),ln((x-38*k,y-20*k),(x-38*k,y-10*k)),ln((x+38*k,y-20*k),(x+38*k,y-10*k))]),U([circle(x,y+28*k,11*k),ln((x,y+30*k),(x,y+52*k))]))
    cl=U([circle(-70,20,60),circle(5,-35,85),circle(85,25,55),rr(-125,20,135,80,28)])
    mon=U([bx(-150,-120,150,70),ln((0,70),(0,125)),ln((-65,128),(65,128))]);doc=o(Polygon([(-95,-140),(40,-140),(95,-85),(95,140),(-95,140)]).buffer(6));fold=ln((40,-140),(40,-85),(95,-85))
    bug=U([o(A.scale(circle(0,25,62),1,1.35)),ar(0,-62,34,180,360),ln((0,-40),(0,105))]+[ln((sg*60,y0),(sg*120,y1)) for sg in(1,-1) for y0,y1 in((-10,-55),(30,30),(70,115))])
    L=[('Shield',o(sh()),ln((-55,0),(-12,45),(62,-42))),('Password',U([bx(-150,-60,150,60,30)]),U([A.rotate(ln((x-24,0),(x+24,0)),a,origin=(x,0)) for x in(-85,0,85) for a in(0,60,120)])),('Lock',*lock(0,-10,1.7)),
    ('Encryption key',U([ci(-80,0,62),ln((-18,0),(145,0)),ln((145,0),(145,48)),ln((95,0),(95,40))]),circle(-80,0,20)),('Fingerprint',U([ar(0,10,130,190,350),ar(0,10,130,20,60),ar(0,10,96,150,390),ar(0,10,62,180,400)]),U([ar(0,10,28,180,360),ln((28,10),(28,60)),ln((-28,10),(-28,110)),ln((0,20),(0,140)),ln((60,50),(52,115))])),('Face scan',U([ln((sx*140,sy*80),(sx*140,sy*140),(sx*80,sy*140)) for sx in(1,-1) for sy in(1,-1)]),U([circle(-45,-35,13),circle(45,-35,13),ln((0,-30),(0,18),(-14,18)),ar(0,15,58,35,145)])),
    ('Virus',U([ci(0,0,75)]+[ln((75*math.cos(a),75*math.sin(a)),(125*math.cos(a),125*math.sin(a))) for a in np.arange(8)*T/8]),U([circle(133*math.cos(a),133*math.sin(a),17) for a in np.arange(8)*T/8]+[circle(-22,-18,13),circle(28,8,16),circle(-14,32,10)])),('Bug',bug,U([circle(-26,20,11),circle(26,20,11),circle(-24,62,9),circle(24,62,9)])),('Phishing',U([bx(-150,-50,70,110),ln((-150,-40),(-40,45),(70,-40))]),U([ln((110,-150),(110,20)),ar(72,20,38,0,180),ln((34,20),(34,-8),(56,14)),ci(110,-150,0.1)])),
    ('Firewall',U([bx(-140,-105,140,115,8),ln((-140,-32),(140,-32)),ln((-140,42),(140,42)),ln((-45,-105),(-45,-32)),ln((50,-105),(50,-32)),ln((0,-32),(0,42)),ln((-90,-32),(-90,42)),ln((90,-32),(90,42)),ln((-45,42),(-45,115)),ln((50,42),(50,115))]),U([B(-45,-26,-6,36)]).buffer(-0) if 0 else B(-38,-98,43,-39)),('Cloud security',o(cl),U([rr(-38,-2,38,58,8),ar(0,0,23,180,360)])),('Server',U([bx(-130,-140,130,-60),bx(-130,-40,130,40),bx(-130,60,130,140)]),U([circle(-90,y,13) for y in(-100,0,100)]+[ln((20,y),(95,y)) for y in(-100,0,100)])),
    ('Database',U([o(A.scale(circle(0,-105,115),1,.34)),ln((-115,-105),(-115,100)),ln((115,-105),(115,100)),A.translate(A.scale(ar(0,0,115,0,180),1,.34,origin=(0,0)),0,100)]),U([A.translate(A.scale(ar(0,0,115,0,180),1,.34,origin=(0,0)),0,y) for y in(-35,33)])),('Secure laptop',U([bx(-115,-100,115,60),ln((-160,95),(160,95)),ln((-160,95),(-115,60)),ln((160,95),(115,60))]),U([rr(-34,-22,34,32,8),ar(0,-20,20,180,360)])),('Mobile security',bx(-80,-150,80,150,26),U([o(A.scale(sh(),.36,.36,origin=(0,0))),ln((-22,122),(22,122))])),
    ('Alert',o(Polygon([(0,-135),(150,120),(-150,120)]).buffer(10)),U([ln((0,-45),(0,40)),circle(0,80,11)])),('Data search',U([ci(-25,-25,95),ln((45,45),(135,135))]),U([ln((-70,-45),(20,-45)),ln((-70,-15),(20,-15)),ln((-70,15),(-15,15))])),('Hacker',U([ar(0,-20,95,180,360),ln((-95,-20),(-95,30),(-150,140)),ln((95,-20),(95,30),(150,140)),ln((-150,140),(150,140)),ar(0,0,62,150,390)]),U([ln((-42,-5),(-12,5)),ln((42,-5),(12,5)),ar(0,42,26,200,340)])),
    ('Global network',U([ci(0,0,140),o(A.scale(circle(0,0,140),.45,1)),ln((-140,0),(140,0))]),U([ln((-120,-68),(120,-68)),ln((-120,68),(120,68))])),('VPN',U([mon]),U([A.translate(A.scale(lock(0,0,.8)[0],1,1),0,-48)])),('Wireless',U([ar(0,85,k,222,318) for k in(200,140)]),U([ar(0,85,80,222,318),circle(0,80,18)])),
    ('Backup',U([ar(0,0,125,-60,200),ln((-160,-15),(-118,-48),(-84,-6)) if 0 else ln((-150,5),(-117,-43),(-70,-10))]),U([ln((0,-65),(0,8),(50,38))])),('Audit report',U([doc,fold]),U([ln((-50,-30),(50,-30)),ln((-50,15),(50,15)),ln((-50,62),(-22,88),(28,38))])),('User access',U([ci(-20,-70,62),ar(-20,130,115,180,360),ln((-135,130),(95,130))]),U([circle(105,-55,40).difference(U([ln((86,-55),(100,-40),(124,-70))]))]))]
    for i,(n,a,b) in enumerate(L):
        x,y=560+(i%6)*976,560+(i//6)*1030;s.group(n.lower().replace(' ','-'));k=1.75
        for g,c in((a,K),(b,Ac)):s.add(at(A.scale(g,k,k,origin=(0,0)),x,y),c)
        Sb.put(s,n,x,y+425,84,K);s.end()
    s.save('cyber-security-icons-set.svg')
def cert():
    W,H=6000,4240;s=S(W,H,'#fffdf7');N='#14284a';G=s.grad('linear',[(0,'#f3d98b'),(.5,'#c9973a'),(1,'#f0d384')],x1=0,y1=0,x2=W,y2=H);Bd,Rg=Font(fp('PlayfairDisplay*.ttf')) if glob.glob('/usr/share/fonts/**/PlayfairDisplay*.ttf',recursive=True) else Font(fp('Inter-Bold.*')),Font(fp('Inter-Regular.*'))
    ld=[LineString([(k*170-H,0),(k*170,H)]) for k in range(0,62)]+[LineString([(k*170,0),(k*170-H,H)]) for k in range(0,62)];f=[0,U([q.buffer(4.5) for q in ld]+[circle(i*85,j*85,17) for i in range(0,72) for j in range(0,51) if (i+j)%2==0])]
    s.group('corners')
    for sx in(0,1):
        for sy in(0,1):
            X,Y=sx*W,sy*H;q=lambda r:Polygon([(X,Y),(X+(1-2*sx)*r,Y),(X,Y+(1-2*sy)*r)]);s.add(q(1420),G);s.add(q(1370),N);s.add(f[1].intersection(q(1330)),'#c9973a',op=.55)
    s.end();s.group('frame');s.add(B(170,170,W-170,H-170).difference(B(196,196,W-196,H-196)),G);s.add(B(236,236,W-236,H-236).difference(B(244,244,W-244,H-244)),N);s.end()
    s.group('text');Bd.put(s,'CERTIFICATE',W/2,1010,470,N,'m',26);Rg.put(s,'OF ACHIEVEMENT',W/2,1260,150,'#a87a26','m',44);Rg.put(s,'This certificate is proudly presented to',W/2,1620,112,'#46546c');s.add(B(W/2-1300,2150,W/2+1300,2159),G);Rg.put(s,'Recipient name',W/2,2095,150,'#9aa4b5');Rg.put(s,'for outstanding performance, dedication and commitment',W/2,2390,108,'#46546c');Rg.put(s,'to the successful completion of the program',W/2,2540,108,'#46546c')
    for x,t in((1750,'DATE'),(W-1750,'SIGNATURE')):s.add(B(x-480,3260,x+480,3267),N);Rg.put(s,t,x,3400,92,N,'m',14)
    s.end();s.group('medal');x,y=W/2,3170
    for sg in(1,-1):s.add(Polygon([(x+sg*20,y+150),(x+sg*230,y+90),(x+sg*330,y+640),(x+sg*210,y+560),(x+sg*110,y+660)]),N)
    s.add(nstar(x,y,390,40,.93),G);s.add(circle(x,y,305),'#fffdf7');s.add(circle(x,y,285),G);s.add(circle(x,y,250),N);s.add(nstar(x,y,165,5,.42),G);s.end();s.save('certificate-of-achievement-template.svg')
def info():
    W,H=6000,3600;s=S(W,H,'#f7f9fc');Bd,Sb,Rg=[Font(fp(f'Inter-{q}.*')) for q in('Bold','SemiBold','Regular')];C=['#2f6fed','#12a594','#f2a20c','#ef5b3c','#8b4fd9'];p=1080;x0=840
    s.group('title');Bd.put(s,'BUSINESS PROCESS',W/2,520,250,'#17243a','m',8);Rg.put(s,'Five step infographic timeline',W/2,740,120,'#6a7890');s.end()
    ic=[U([circle(-25,-25,80).difference(circle(-25,-25,54)),LineString([(38,38),(105,105)]).buffer(17)]),U([circle(0,-30,74),B(-34,30,34,66),B(-34,80,34,100)]),U([B(-100,20,-50,100),B(-25,-30,25,100),B(50,-90,100,100)]),U([circle(0,0,72)]+[A.rotate(B(-17,-108,17,-60),a,origin=(0,0)) for a in range(0,360,45)]).difference(circle(0,0,32)),nstar(0,6,115,5,.45)]
    N=['Research','Idea','Strategy','Execution','Success']
    for i in range(5):
        x=x0+i*p;y=1700;s.group(f'step-{i+1}');h=430;q=Polygon([(x-500,y-h/2),(x+380,y-h/2),(x+560,y),(x+380,y+h/2),(x-500,y+h/2),(x-320,y)]).buffer(-22,join_style=1).buffer(22);s.add(q,C[i]);Bd.put(s,f'0{i+1}',x+50,y+72,200,'#ffffff')
        s.add(B(x+47,y+h/2+10,x+53,y+500),C[i]);X,Y=x+50,y+660;s.add(circle(X,Y+14,176),'#17243a',op=.1);s.add(circle(X,Y,170),'#ffffff');s.add(circle(X,Y,170).difference(circle(X,Y,152)),C[i]);s.add(at(A.scale(ic[i],.85,.85,origin=(0,0)),X,Y),C[i])
        Sb.put(s,N[i],X,Y+390,136,'#17243a');Rg.put(s,'Add your text here',X,Y+560,84,'#6a7890');Rg.put(s,'to describe this step',X,Y+680,84,'#6a7890');s.end()
    s.save('infographic-five-steps-timeline.svg')
def waves():
    W,H=6000,3375;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('linear',[(0,'#0a1033'),(1,'#1b0f3f')],x1=0,y1=0,x2=W,y2=H)+'"/>');s.group('lines');x=np.linspace(-20,W+20,170)
    for k in range(70):
        t=k/69;y=H*.56+(t-.5)*1500*np.sin(x/W*math.pi*1.15+.25)+330*np.sin(x/W*T*.95+t*2.4)+120*np.sin(x/W*T*2.1+t*4.2+1)
        g=s.grad('linear',[(0,'#18e0ff',.05),(.3,'#%02x%02x%02x'%tuple(int(255*c) for c in colorsys.hsv_to_rgb(.52+t*.2,.8,1)),.95),(.7,'#%02x%02x%02x'%tuple(int(255*c) for c in colorsys.hsv_to_rgb(.70+t*.2,.72,1)),.95),(1,'#ff4fd8',.05)],x1=0,y1=0,x2=W,y2=0)
        s.add(LineString(np.c_[x,y]).buffer(3.4+2.2*math.sin(t*math.pi),2),g)
    s.end();s.save('abstract-neon-wave-lines-background.svg')
if __name__=='__main__':
    import sys
    for n in sys.argv[1:] or ['icons','cert','info','waves']:globals()[n]();print(n)
