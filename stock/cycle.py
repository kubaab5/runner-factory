import cairocffi as C, numpy as np, math, sys, subprocess
W,H=1920,1080; FPS=30; DUR=12; N=FPS*DUR; TAU=math.tau
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def hx(s): return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
COLD,COOL,HOT,WARM=hx('2f9bff'),hx('7fd4ff'),hx('ff4a3d'),hx('ffa24a')
# ---------- pipe path, in flow order, as a polyline with round corners
ROWS=6
def coil(x0,x1,y0,y1,start_left,down):
    pts=[];ys=np.linspace(y0,y1,ROWS)
    if not down: ys=ys[::-1]
    left=start_left
    for y in ys:
        a,b=(x0,x1) if left else (x1,x0); pts+=[(a,y),(b,y)]; left=not left
    return pts
def rnd(pts,r):
    out=[np.array(pts[0],float)]
    for i in range(1,len(pts)-1):
        p0,p,p1=(np.array(q,float) for q in pts[i-1:i+2])
        d0,d1=p0-p,p1-p; l0,l1=np.hypot(*d0),np.hypot(*d1)
        k=min(r,l0/2,l1/2); a=p+d0/l0*k; b=p+d1/l1*k
        for t in np.linspace(0,1,14): out.append((1-t)**2*a+2*t*(1-t)*p+t*t*b)
    out.append(np.array(pts[-1],float)); return out
EV=coil(300,560,400,740,False,False)   # evaporator: in at bottom right, out at top left/right
CO=coil(1360,1620,400,740,True,True)   # condenser: in at top left
# evaporator has 6 rows: starts right at the bottom, ends right at the top
seg=dict(
 suction=rnd([EV[-1],(640,400),(640,232),(886,232)],34),
 disch=rnd([(1034,232),(1280,232),(1280,400),CO[0]],34),
 cond=rnd(CO,34), liquid=rnd([CO[-1],(1280,740),(1280,880),(1006,880)],34),
 mixl=rnd([(914,880),(640,880),(640,740),EV[0]],34), evap=rnd(EV,34))
seg['liquid'][0]=np.array(CO[-1],float)
order=['mixl','evap','suction','disch','cond','liquid']
# coil end checks
P=[];tag=[]
for n in order:
    for q in seg[n]: P.append(q); tag.append(n)
P=np.array(P)
def resample(pts,step=2.0):
    pts=np.array(pts);d=np.hypot(*np.diff(pts,axis=0).T);keep=np.r_[True,d>1e-6];pts=pts[keep]
    d=np.hypot(*np.diff(pts,axis=0).T);s=np.r_[0,np.cumsum(d)];n=int(s[-1]/step)
    t=np.linspace(0,s[-1],n);return np.c_[np.interp(t,s,pts[:,0]),np.interp(t,s,pts[:,1])]
S={n:resample(seg[n]) for n in order}
XY=np.concatenate([S[n] for n in order]); 
sm=lambda t:t*t*(3-2*t)
cols=[];dens=[];liq=[]
for n in order:
    m=len(S[n])
    for i in range(m):
        t=i/m
        if n=='mixl': c,l=COLD,.75
        elif n=='evap': c,l=mix(COLD,COOL,sm(t)),.75*(1-min(1,t*1.12))
        elif n=='suction': c,l=COOL,0
        elif n=='disch': c,l=HOT,0
        elif n=='cond': c,l=mix(HOT,WARM,sm(t)),min(1,max(0,(t-.1)*1.2))
        else: c,l=WARM,1
        cols.append(c);liq.append(l);dens.append(1+3.2*l)
cols=np.array(cols);liq=np.array(liq);dens=np.array(dens,float)
F=np.r_[0,np.cumsum(dens)];F/=F[-1]
NP=390; SHIFT=78            # beads in the loop, beads advanced per loop: seamless
rng=np.random.default_rng(4);JIT=rng.uniform(-1,1,NP);RAD=rng.uniform(.75,1.2,NP)
def stroke(c,pts,w,col,a=1):
    c.new_path();c.move_to(*pts[0])
    for q in pts[1:]:c.line_to(*q)
    c.set_line_width(w);c.set_source_rgba(*col,a);c.stroke()
def rr(c,x,y,w,h,r):
    c.new_path();c.arc(x+w-r,y+r,r,-TAU/4,0);c.arc(x+w-r,y+h-r,r,0,TAU/4);c.arc(x+r,y+h-r,r,TAU/4,TAU/2);c.arc(x+r,y+r,r,TAU/2,TAU*3/4);c.close_path()
def lin(x0,y0,x1,y1,*st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,col,*a in st:g.add_color_stop_rgba(o,*col,a[0] if a else 1)
    return g
def glow(c,x,y,r,col,a):
    g=C.RadialGradient(x,y,0,x,y,r)
    for o in np.linspace(0,1,9):g.add_color_stop_rgba(o,*col,a*(1-o)**2)
    c.set_source(g);c.rectangle(x-r,y-r,2*r,2*r);c.fill()
def coloured(c,w,a,lift=0):
    c.set_line_cap(C.LINE_CAP_BUTT)
    st=0
    for n in order:
        m=len(S[n]);k=10
        for i in range(0,m-1,k):
            j=min(m-1,i+k+2);col=mix(cols[st+i],(1,1,1),lift)
            c.new_path();c.move_to(*S[n][i])
            for q in range(i+1,j+1):c.line_to(*S[n][q])
            c.set_line_width(w);c.set_source_rgb(*mix(hx('0b1730'),col,a));c.stroke()
        st+=m
def static(sc):
    s=C.ImageSurface(C.FORMAT_RGB24,int(W*sc),int(H*sc));c=C.Context(s);c.scale(sc,sc)
    c.set_line_join(C.LINE_JOIN_ROUND)
    c.set_source(lin(0,0,0,H,(0,hx('0d1b33')),(1,hx('081021'))));c.paint()
    glow(c,330,570,760,COLD,.30);glow(c,1590,570,760,HOT,.26)
    # fins
    for x0 in(276,1336):
        rr(c,x0,356,308,428,18);c.set_source_rgba(1,1,1,.045);c.fill()
        for i in range(27):
            x=x0+17+i*10.55;c.rectangle(x,368,3.4,404);c.set_source(lin(0,368,0,772,(0,hx('b9c9e4'),.38),(.5,hx('8094b8'),.22),(1,hx('b9c9e4'),.34)));c.fill()
        for y in(350,776):
            rr(c,x0-8,y,324,14,7);c.set_source(lin(0,y,0,y+14,(0,hx('9fb2d2')),(1,hx('52678e'))));c.fill()
    for n in order:
        stroke(c,S[n],44,(0,0,0),.28)
    for n in order:stroke(c,S[n],38,hx('c4d3ea'))
    for n in order:stroke(c,S[n],31,hx('0b1730'))
    coloured(c,29,.42)
    s.flush();a=np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),-1,4)
    g=np.random.default_rng(1).normal(0,1.5,a.shape[:2])[...,None]   # fine grain hides banding
    a=np.clip(a.astype(np.float32)+g,0,255).round().astype(np.uint8)
    return C.ImageSurface.create_for_data(bytearray(a.tobytes()),C.FORMAT_RGB24,a.shape[1],a.shape[0])
def fan(c,x,y,R,ang,d):
    rr(c,x-24,y-R-20,48,14,7);c.set_source_rgb(*hx('8fa3c6'));c.fill()
    rr(c,x-24,y+R+6,48,14,7);c.fill()
    bl=sorted(((math.cos(ang+k*TAU/5),math.sin(ang+k*TAU/5)) for k in range(5)))
    for z,s in bl:
        l=.55+.45*(z+1)/2;w=11+9*abs(z)
        c.new_path();c.move_to(x-7,y);c.curve_to(x-w,y+s*R*.4,x-w,y+s*R*.8,x-w*.5,y+s*R);c.curve_to(x,y+s*R*1.04,x+w*.4,y+s*R,x+w*.8,y+s*R*.86);c.curve_to(x+w,y+s*R*.5,x+9,y+s*R*.2,x+7,y);c.close_path()
        c.set_source_rgb(*(q*l for q in hx('dfe9f8')));c.fill()
    rr(c,x-17,y-25,34,50,13);c.set_source(lin(0,y-25,0,y+25,(0,hx('f2f7ff')),(1,hx('6d82aa'))));c.fill()
AIR=[(y,rng.uniform()) for y in(418,486,554,622,690,732)]
def air(c,xa,xb,c0,c1,cx0,cx1,f):
    # streaks travel xa->xb and change colour while they cross the coil cx0..cx1
    L=xb-xa;c.set_line_cap(C.LINE_CAP_BUTT)
    for i,(y,ph) in enumerate(AIR):
        for k in range(3):
            u=(ph+k/3+f*4)%1; n=22;ln=.17
            for q in range(n):
                v=u-ln*q/n
                if v<0 or v>1:continue
                x=xa+L*v;x2=xa+L*max(0,v-ln/n);t=min(1,max(0,(x-cx0)/(cx1-cx0)))
                wob=lambda xx:y+7*math.sin(xx/62+i*1.7)
                a=(1-q/n)*min(1,v*7,(1-v)*7)*.85
                if min(cx0,cx1)<x<max(cx0,cx1):a*=.35
                c.set_source_rgba(*mix(c0,c1,sm(t)),a);c.set_line_width(7*(1-.55*q/n));c.move_to(x,wob(x));c.line_to(x2,wob(x2));c.stroke()
def compressor(c,f):
    a=f*TAU*12                                # 12 turns per loop
    cx,top,w=960,172,148;x=cx-w/2;crx,cry=cx,446;r=36;rod=128
    pinx,piny=crx+r*math.sin(a),cry-r*math.cos(a)
    py=piny-math.sqrt(rod*rod-(pinx-crx)**2)  # wrist pin
    head=py-26; tdc=cry-r-rod-26; v=(head-tdc)/(2*r)   # 0 top, 1 bottom
    down=math.sin(a)>0; 
    press=1-sm(min(1,v/.22)) if down else sm(min(1,(1-v)/.7))
    # crankcase and cylinder shell
    c.new_path();c.arc(crx,cry,88,0,TAU);c.set_source(lin(0,cry-88,0,cry+88,(0,hx('6b80a9')),(1,hx('2d3d61'))));c.fill()
    rr(c,x-20,top-24,w+40,232,20);c.set_source(lin(x-20,0,x+w+20,0,(0,hx('54698f')),(.25,hx('c3d2ea')),(.75,hx('8fa4c8')),(1,hx('435679'))));c.fill()
    rr(c,x,top,w,212,8);c.set_source_rgb(*hx('0b1730'));c.fill()
    c.new_path();c.arc(crx,cry,71,0,TAU);c.set_source_rgb(*hx('0f1d3a'));c.fill()
    c.rectangle(cx-40,top+190,80,50);c.fill()
    # ports
    for px,col in((x-22,COOL),(x+w-4,HOT)):
        c.rectangle(px,232-15,26,30);c.set_source_rgb(*mix(hx('0b1730'),col,.45));c.fill()
    # gas
    gh=head-top;col=mix(COOL,HOT,press)
    c.rectangle(x,top,w,gh);c.set_source_rgba(*col,.34+.3*press);c.fill()
    vis=min(1,v*3.2) if down else min(1,max(0,v*4.5))
    for i in range(16):
        dx=GX[i]+9*math.sin(a*2+i*2.4);dy=GY[i]
        c.new_path();c.arc(x+16+(w-32)*min(1,max(0,dx/100)),top+10+(gh-20)*dy,5.6,0,TAU);c.set_source_rgba(*mix(col,(1,1,1),.55),vis);c.fill()
    # reed valves, hinged at the top of each port
    for px,op,s in((x+2,down and v>.06,1),(x+w-2,(not down) and v<.42,1)):
        o=math.sin(TAU/2*((v-.06)/.94 if s else v/.42)) if op else 0
        c.move_to(px,214);c.line_to(px+(22*o if s else 0),214+36*math.cos(o*.6));c.set_line_width(6);c.set_line_cap(C.LINE_CAP_ROUND);c.set_source_rgb(*hx('ffe08a'));c.stroke()
    # piston, rod, crank
    c.set_line_cap(C.LINE_CAP_ROUND)
    c.new_path();c.arc(crx,cry,54,0,TAU);c.set_source(lin(0,cry-54,0,cry+54,(0,hx('a9bbd9')),(1,hx('566b93'))));c.fill()
    c.new_path();c.arc(crx-(pinx-crx)*.75,cry-(piny-cry)*.75,17,0,TAU);c.set_source_rgba(*hx('33456b'),1);c.fill()
    rr(c,x+3,head,w-6,54,7);c.set_source(lin(x,0,x+w,0,(0,hx('7e93b8')),(.3,hx('f4f8ff')),(1,hx('7489b0'))));c.fill()
    for k in(9,19):c.rectangle(x+3,head+k,w-6,4);c.set_source_rgba(*hx('33456b'),.85);c.fill()
    c.move_to(pinx,piny);c.line_to(cx,py+8);c.set_line_width(21);c.set_source_rgb(*hx('d9e4f5'));c.stroke()
    for qx,qy,q in((pinx,piny,17),(cx,py+8,13)):
        c.new_path();c.arc(qx,qy,q,0,TAU);c.set_source_rgb(*hx('f4f8ff'));c.fill();c.new_path();c.arc(qx,qy,q*.45,0,TAU);c.set_source_rgb(*hx('33456b'));c.fill()
GX=rng.uniform(4,96,16);GY=(np.arange(16)+.5)/16;rng.shuffle(GY)
def valve(c,f):
    x,y=960,880
    rr(c,x-62,y-50,124,100,18);c.set_source(lin(0,y-50,0,y+50,(0,hx('d8e4f6')),(1,hx('5b7098'))));c.fill()
    c.new_path();c.move_to(x+62,y-15);c.line_to(x+26,y-15);c.line_to(x+7,y-4);c.line_to(x-7,y-4);c.line_to(x-40,y-15);c.line_to(x-62,y-15)
    c.line_to(x-62,y+15);c.line_to(x-40,y+15);c.line_to(x-7,y+4);c.line_to(x+7,y+4);c.line_to(x+26,y+15);c.line_to(x+62,y+15);c.close_path()
    c.set_source_rgb(*hx('0b1730'));c.fill_preserve();c.set_source(lin(x+62,0,x-62,0,(0,WARM,.85),(.46,WARM,.9),(.56,COLD,.9),(1,COLD,.6)));c.fill()
    rr(c,x-9,y-98,18,60,6);c.set_source_rgb(*hx('b7c7e1'));c.fill();rr(c,x-38,y-116,76,24,12);c.set_source(lin(0,y-116,0,y-92,(0,hx('ffe9a8')),(1,hx('d99a2b'))));c.fill()
    c.new_path();c.move_to(x-13,y-46);c.line_to(x+13,y-46);c.line_to(x,y-3);c.close_path();c.set_source_rgb(*hx('f4f8ff'));c.fill()
    for i in range(26):                      # liquid flashes into a cold spray
        u=(i/26*7%1+f*16)%1;sp=((i*.618)%1-.5)*2
        c.new_path();c.arc(x-8-u*54,y+sp*min(12,3+u*22),1.6+2.2*u,0,TAU);c.set_source_rgba(1,1,1,.9*(1-u*.6));c.fill()
    for i in range(6):
        u=((i/6+f*16)%1);c.new_path();c.arc(x+60-u*50,y+(6 if i%2 else -6)*(1-u),4.4,0,TAU);c.set_source_rgba(*mix(WARM,(1,1,1),.5),.95*min(1,4*u,4*(1-u)));c.fill()
def dots(c,f):
    u=(np.arange(NP)+f*SHIFT)/NP%1
    k=np.clip(np.searchsorted(F,u)-1,0,len(XY)-2)
    # identity travels with the bead so jitter must repeat after SHIFT beads: use a period
    id=np.arange(NP)%SHIFT
    d=XY[np.minimum(k+1,len(XY)-1)]-XY[np.maximum(k-1,0)];L=np.hypot(*d.T);L[L==0]=1
    nx,ny=-d[:,1]/L,d[:,0]/L
    for i in range(NP):
        q=k[i]
        if L[i]>12:continue
        l=liq[q];off=JIT[id[i]]*(8.5-1.5*l);r=(4.2+2.6*l)*RAD[id[i]]
        c.new_path();c.arc(XY[q,0]+nx[i]*off,XY[q,1]+ny[i]*off,r,0,TAU);c.set_source_rgba(*mix(cols[q],(1,1,1),.42),.95);c.fill()
def frame(bg,sc,i):
    s=C.ImageSurface(C.FORMAT_RGB24,int(W*sc),int(H*sc));c=C.Context(s);c.set_source_surface(bg);c.paint();c.scale(sc,sc);f=i/N
    air(c,860,40,hx('ffb27a'),COLD,570,290,f);air(c,1060,1880,hx('8fb6e8'),HOT,1350,1630,f)
    dots(c,f)
    for n in order:                          # glass highlight
        pass
    fan(c,716,570,150,f*TAU*18,-1);fan(c,1204,570,150,f*TAU*18,1)
    compressor(c,f);valve(c,f);return s
if __name__=='__main__':
    if sys.argv[1]=='still':
        bg=static(1)
        for i in map(int,sys.argv[2:]):frame(bg,1,i).write_to_png(f's{i}.png')
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);bg=static(2)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s','3840x2160','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(bytes(frame(bg,2,i).get_data()))
        p.stdin.close();p.wait()
