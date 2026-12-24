import cairocffi as C, numpy as np, math, sys, subprocess, os
W,H=1920,1080; FPS=30; DUR=12; N=FPS*DUR; TAU=math.tau
mix=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b))
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
sm=lambda t:(lambda q:q*q*(3-2*q))(min(1,max(0,t)))
def rnd(pts,r=34):
    out=[np.array(pts[0],float)]
    for i in range(1,len(pts)-1):
        p0,p,p1=(np.array(q,float) for q in pts[i-1:i+2]);d0,d1=p0-p,p1-p;l0,l1=np.hypot(*d0),np.hypot(*d1)
        k=min(r,l0/2,l1/2);a=p+d0/l0*k;b=p+d1/l1*k
        for t in np.linspace(0,1,14):out.append((1-t)**2*a+2*t*(1-t)*p+t*t*b)
    return out+[np.array(pts[-1],float)]
def resample(pts,step=2.):
    pts=np.array(pts);d=np.hypot(*np.diff(pts,axis=0).T);pts=pts[np.r_[True,d>1e-6]]
    d=np.hypot(*np.diff(pts,axis=0).T);s=np.r_[0,np.cumsum(d)];t=np.linspace(0,s[-1],max(3,int(s[-1]/step)))
    return np.c_[np.interp(t,s,pts[:,0]),np.interp(t,s,pts[:,1])]
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2);c.new_path();c.arc(x+w-r,y+r,r,-TAU/4,0);c.arc(x+w-r,y+h-r,r,0,TAU/4);c.arc(x+r,y+h-r,r,TAU/4,TAU/2);c.arc(x+r,y+r,r,TAU/2,TAU*3/4);c.close_path()
def lin(x0,y0,x1,y1,*st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,col,*a in st:g.add_color_stop_rgba(o,*col,a[0] if a else 1)
    return g
def box(c,x,y,w,h,r,a='d8e4f6',b='5b7098',horiz=False):
    rr(c,x,y,w,h,r);c.set_source(lin(x,y,x+w if horiz else x,y if horiz else y+h,(0,hx(a)),(1,hx(b))));c.fill()
def flat(c,x,y,w,h,r,col,al=1):rr(c,x,y,w,h,r);c.set_source_rgba(*(hx(col) if isinstance(col,str) else col),al);c.fill()
def disc(c,x,y,r,col,al=1):c.new_path();c.arc(x,y,r,0,TAU);c.set_source_rgba(*(hx(col) if isinstance(col,str) else col),al);c.fill()
def line(c,pts,w,col,al=1,cap=C.LINE_CAP_ROUND):
    c.new_path();c.move_to(*pts[0])
    for q in pts[1:]:c.line_to(*q)
    c.set_line_cap(cap);c.set_line_join(C.LINE_JOIN_ROUND);c.set_line_width(w);c.set_source_rgba(*(hx(col) if isinstance(col,str) else col),al);c.stroke()
def glow(c,x,y,r,col,a):
    g=C.RadialGradient(x,y,0,x,y,r)
    for o in np.linspace(0,1,9):g.add_color_stop_rgba(o,*col,a*(1-o)**2)
    c.set_source(g);c.rectangle(x-r,y-r,2*r,2*r);c.fill()
DARK=hx('0b1730')
class Flow:
    """Beads on a path. segs: (points, colour(t), density(t), half width of bead band, draw pipe?)"""
    def __init__(s,segs,n,shift,seed=4,size=1,closed=True):
        s.S=[resample(q[0]) for q in segs];s.segs=segs;s.XY=np.concatenate(s.S);co=[];de=[];wi=[]
        for q,pts in zip(segs,s.S):
            for i in range(len(pts)):
                t=i/len(pts);co.append(q[1](t));de.append(1+3.2*q[2](t));wi.append(q[3](t) if callable(q[3]) else q[3])
        s.col=co;s.liq=(np.array(de)-1)/3.2;s.w=wi;F=np.r_[0,np.cumsum(de)];s.F=F/F[-1]
        s.sh=shift;s.n=n//shift*shift if shift else n;g=np.random.default_rng(seed);p=shift or n;s.j=g.uniform(-1,1,p);s.r=g.uniform(.75,1.2,p);s.p=p;s.size=size
        d=np.gradient(s.XY,axis=0);L=np.hypot(*d.T);L[L==0]=1;s.nx,s.ny=-d[:,1]/L,d[:,0]/L
    def pipe(s,c,w=31,tint=.42):
        P=[(q,p) for q,p in zip(s.segs,s.S) if q[4]]
        for ww,col,al in((w+13,(0,0,0),.28),(w+7,hx('c4d3ea'),1),(w,DARK,1)):
            for q,p in P:line(c,p,ww,col,al,C.LINE_CAP_BUTT)
        for q,p in P:
            for i in range(0,len(p)-1,10):line(c,p[i:i+13],w-2,mix(DARK,q[1](i/len(p)),tint),1,C.LINE_CAP_BUTT)
    def beads(s,c,adv,colour=None):
        u=(np.arange(s.n)+adv*(s.sh or 1))/s.n%1;k=np.clip(np.searchsorted(s.F,u)-1,0,len(s.XY)-1)
        for i in range(s.n):
            q=k[i];l=s.liq[q];o=s.j[i%s.p]*s.w[q];r=(4.2+2.6*l)*s.r[i%s.p]*s.size
            disc(c,s.XY[q,0]+s.nx[q]*o,s.XY[q,1]+s.ny[q]*o,r,mix(colour or s.col[q],(1,1,1),.42),.95)
def bulb(c,x,y,on):
    if on:glow(c,x,y-20,250,hx('ffd75a'),.75*on)
    c.new_path();c.arc(x,y-24,62,TAU*.36,TAU*1.14);c.line_to(x+24,y+52);c.line_to(x-24,y+52);c.close_path();c.set_source_rgb(*mix(hx('5d7096'),hx('fff0a8'),on));c.fill()
    line(c,[(x-11,y+48),(x-22,y-18),(x-8,y-6),(x,y-22),(x+8,y-6),(x+22,y-18),(x+11,y+48)],5,mix(hx('33456b'),hx('ff9a1f'),on))
    for k in range(3):box(c,x-26,y+52+k*13,52,11,5,'dfe9f8','6d82aa')
def bg(sc,top,bot,glows,paint):
    s=C.ImageSurface(C.FORMAT_RGB24,int(W*sc),int(H*sc));c=C.Context(s);c.scale(sc,sc)
    c.set_source(lin(0,0,0,H,(0,hx(top)),(1,hx(bot))));c.paint()
    for g in glows:glow(c,*g)
    paint(c);s.flush();a=np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),-1,4)
    a=np.clip(a.astype(np.float32)+np.random.default_rng(1).normal(0,1.5,a.shape[:2])[...,None],0,255).round().astype(np.uint8)
    return C.ImageSurface.create_for_data(bytearray(a.tobytes()),C.FORMAT_RGB24,a.shape[1],a.shape[0])
def main(name,back,draw):
    def fr(b,sc,i):
        s=C.ImageSurface(C.FORMAT_RGB24,int(W*sc),int(H*sc));c=C.Context(s);c.set_source_surface(b);c.paint();c.scale(sc,sc);draw(c,i/N);return s
    if sys.argv[1]=='still':
        b=back(1)
        for i in map(int,sys.argv[2:]):fr(b,1,i).write_to_png(f'{name}-{i}.png')
    elif sys.argv[1]=='part':
        a,e=int(sys.argv[2]),int(sys.argv[3]);b=back(2)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s','3840x2160','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,e):p.stdin.write(bytes(fr(b,2,i).get_data()))
        p.stdin.close();p.wait()
    else:
        me=sys.argv[0];ps=[subprocess.Popen([sys.executable,me,'part',str(a),str(e),f'{name}.{k}.mp4']) for k,(a,e) in enumerate(((0,N//2),(N//2,N)))]
        [p.wait() for p in ps];open(name+'.txt','w').write(f'file {name}.0.mp4\nfile {name}.1.mp4\n')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',name+'.txt','-c','copy','-movflags','+faststart',name+'-4k.mp4'],check=True)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',name+'-4k.mp4','-vf','scale=1280:-2','-crf','20','-movflags','+faststart',name+'-preview.mp4'],check=True)
        for x in('.0.mp4','.1.mp4','.txt'):os.remove(name+x)
