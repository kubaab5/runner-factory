import math,numpy as np,random
from shapely.geometry import Polygon,LineString,Point,box as B,MultiPolygon
from shapely.ops import unary_union as U
from shapely import affinity as A
T=math.tau
class S:
    def __init__(s,w,h,bg=None):s.w,s.h,s.o,s.d,s.n=w,h,[],[],0;s.R=B(0,0,w,h);bg and s.o.append(f'<rect width="{w}" height="{h}" fill="{bg}"/>')
    def grad(s,kind,stops,**k):
        s.n+=1;i=f'g{s.n}';a=' '.join(f'{x}="{y}"' for x,y in k.items())
        s.d.append(f'<{kind}Gradient id="{i}" gradientUnits="userSpaceOnUse" {a}>'+''.join(f'<stop offset="{o}" stop-color="{c}"'+(f' stop-opacity="{q[0]}"' if q else '')+'/>' for o,c,*q in stops)+f'</{kind}Gradient>');return f'url(#{i})'
    def add(s,g,fill,clip=True,op=None):
        if clip:g=g.intersection(s.R)
        if g.is_empty:return
        P=[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.5]
        if not P:return
        d=''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z' for p in P for r in [p.exterior,*p.interiors])
        s.o.append(f'<path fill="{fill}" fill-rule="evenodd"'+(f' fill-opacity="{op}"' if op else '')+f' d="{d}"/>')
    def group(s,name):s.o.append(f'<g id="{name}">')
    def end(s):s.o.append('</g>')
    def save(s,f):
        open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}"><defs>{"".join(s.d)}</defs>{"".join(s.o)}</svg>')
        import cairosvg;cairosvg.svg2png(url=f,write_to=f[:-4]+'.png',output_width=1100)
def ngon(n,cx,cy,edge,rot):
    r=edge/2/math.sin(math.pi/n);return [(cx+r*math.cos(rot+T*k/n),cy+r*math.sin(rot+T*k/n)) for k in range(n)]
def rays(poly,ang):
    """Kaplan's pairing: each edge midpoint sends two rays, joined with the partner that gives the shortest path"""
    n=len(poly);R_=[];c=np.mean(poly,axis=0)
    for i in range(n):
        p,q=np.array(poly[i]),np.array(poly[(i+1)%n]);m=(p+q)/2;e=(q-p)/np.hypot(*(q-p));nn=np.array([-e[1],e[0]]);nn=nn if np.dot(c-m,nn)>0 else -nn
        R_+=[(i,m,e*math.cos(ang)+nn*math.sin(ang)),(i,m,-e*math.cos(ang)+nn*math.sin(ang))]
    C_=[]
    for a in range(len(R_)):
        for b in range(a+1,len(R_)):
            if R_[a][0]==R_[b][0]:continue
            M=np.array([R_[a][2],-R_[b][2]]).T;d=R_[b][1]-R_[a][1]
            if abs(np.linalg.det(M))<1e-9:
                if abs(R_[a][2][0]*d[1]-R_[a][2][1]*d[0])<1e-6 and np.dot(R_[a][2],d)>0:C_.append((np.hypot(*d),a,b,(R_[a][1]+R_[b][1])/2))
                continue
            t=np.linalg.solve(M,d)
            if t[0]>1e-6 and t[1]>1e-6:C_.append((t[0]+t[1],a,b,R_[a][1]+R_[a][2]*t[0]))
    used=set();out=[]
    for l,a,b,x in sorted(C_,key=lambda q:round(q[0],4)):
        if a in used or b in used:continue
        used|={a,b};out.append(LineString([R_[a][1],x,R_[b][1]]))
    return out
def tiling(kind,L):
    """returns (w,h, polygons in one repeat plus margin)"""
    P=[]
    if kind=='488':
        a=L/(1+math.sqrt(2));
        for i in range(-1,3):
            for j in range(-1,3):P+=[ngon(8,i*L,j*L,a,math.pi/8),ngon(4,(i+.5)*L,(j+.5)*L,a,0)]
        return L,L,P
    if kind=='666':
        a=L/math.sqrt(3);h=3*a
        for i in range(-1,3):
            for j in range(-1,3):P+=[ngon(6,i*L,j*h,a,math.pi/6),ngon(6,(i+.5)*L,(j+.5)*h,a,math.pi/6)]
        return L,h,P
    if kind=='31212':
        a=L*math.tan(math.pi/12);h=L*math.sqrt(3)
        for i in range(-1,3):
            for j in range(-1,3):
                for dx,dy in((0,0),(.5,.5)):
                    x,y=(i+dx)*L,(j+dy)*h;P.append(ngon(12,x,y,a,math.pi/12))
                    r=L/math.sqrt(3)
                    for s in(1,-1):P.append(ngon(3,x,y+s*r,a,s*math.pi/2+math.pi if 1 else 0))
        return L,h,P
    if kind=='4612':
        a=L/(3+math.sqrt(3));h=L*math.sqrt(3)
        for i in range(-1,3):
            for j in range(-1,3):
                for dx,dy in((0,0),(.5,.5)):
                    x,y=(i+dx)*L,(j+dy)*h;P.append(ngon(12,x,y,a,math.pi/12));r=L/math.sqrt(3)
                    for s in(1,-1):P.append(ngon(6,x,y+s*r,a,0))
                    for k in range(3):P.append(ngon(4,x+L/2*math.cos(k*T/6),y+L/2*math.sin(k*T/6),a,k*T/6+math.pi/4))
        return L,h,P
def star(kind,L,ang,w,x0,y0,W_,H_):
    """faces of the star pattern grouped by size (0 = largest), and the band, over a W_ x H_ area"""
    from shapely.ops import polygonize
    from shapely import set_precision
    tw,th,P=tiling(kind,L);base=B(0,0,tw,th);seg=[]
    for p in P:seg+=rays(p,ang)
    net=U([set_precision(q,.01) for q in seg]);band_=net.buffer(w/2,join_style=2,mitre_limit=4,cap_style=2).intersection(base)
    cl={}
    for f in polygonize(net):
        if f.intersects(base):cl.setdefault(round(math.log(max(f.area,1))*6),[]).append(f.intersection(base))
    nx,ny=math.ceil(W_/tw)+1,math.ceil(H_/th)+1;R=B(x0,y0,x0+W_,y0+H_)
    rep=lambda g:U([A.translate(g,x0+i*tw,y0+j*th) for i in range(nx) for j in range(ny)]).buffer(.05).intersection(R)
    return [rep(U(cl[k])) for k in sorted(cl,reverse=True)],rep(band_),(tw,th)
def circle(x,y,r):return Point(x,y).buffer(r,64)
def crescent(x,y,r,k=.82,dx=.36,dy=-.1):return circle(x,y,r).difference(circle(x+r*dx,y+r*dy,r*k))
def nstar(x,y,r,n=5,q=.42,rot=-T/4):return Polygon([(x+(r if i%2==0 else r*q)*math.cos(rot+i*T/2/n),y+(r if i%2==0 else r*q)*math.sin(rot+i*T/2/n)) for i in range(2*n)])
def bez(*p,n=40):
    t=np.linspace(0,1,n)[:,None];p=[np.array(q,float) for q in p]
    return [tuple(x) for x in ((1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3])]
def arch(x,y,w,h,k=.62):
    """pointed arch with its base at y+h"""
    s=y+h*k*0+w*.62;l=bez((x,y+s-y),(x,y+w*.25),(x+w*.33,y+w*.16),(x+w/2,y));r=[(2*x+w-a,b) for a,b in l[::-1]]
    return Polygon([(x,y+h)]+l+r+[(x+w,y+h)])
def ogee(cx,yb,w,h):
    l=bez((cx-w/2,yb),(cx-w*.72,yb-h*.42),(cx-w*.2,yb-h*.62),(cx,yb-h));return Polygon(l+[(2*cx-a,b) for a,b in l[::-1]])
def dome(cx,yb,w):
    g=[ogee(cx,yb,w,w*1.0),B(cx-w*.52,yb-w*.03,cx+w*.52,yb+w*.09),B(cx-w*.012,yb-w*1.22,cx+w*.012,yb-w*.95),crescent(cx,yb-w*1.29,w*.07,.8,.35,-.35),circle(cx,yb-w*1.1,w*.028)]
    return U(g)
def minaret(cx,yb,w,h):
    g=[B(cx-w/2,yb-h,cx+w/2,yb),B(cx-w*.85,yb-h*.62,cx+w*.85,yb-h*.59),B(cx-w*.85,yb-h-w*.2,cx+w*.85,yb-h+w*.12),B(cx-w*.36,yb-h-w*1.5,cx+w*.36,yb-h),B(cx-w*.55,yb-h-w*1.65,cx+w*.55,yb-h-w*1.45)]
    return U(g+[A.translate(dome(0,0,w*.95),cx,yb-h-w*1.6)])
def lantern(s,cx,y,w,top,col,glow,dark,line=0):
    h=w*1.55;s.add(B(cx-w*.012-line,top,cx+w*.012+line,y),col)
    ring=circle(cx,y+w*.08,w*.09).difference(circle(cx,y+w*.08,w*.055));s.add(ring,col);y0=y+w*.17
    s.add(ogee(cx,y0+w*.42,w*.62,w*.42),col);s.add(B(cx-w*.4,y0+w*.4,cx+w*.4,y0+w*.48),col)
    b=Polygon([(cx-w*.36,y0+w*.48),(cx+w*.36,y0+w*.48),(cx+w*.5,y0+w*.75),(cx+w*.36,y0+h*.92),(cx-w*.36,y0+h*.92),(cx-w*.5,y0+w*.75)])
    s.add(b,col);
    for a,e in((-.33,-.13),(-.1,.1),(.13,.33)):
        x0,x1=cx+w*a,cx+w*e;k=arch(x0,y0+w*.56,x1-x0,h*.92-w*.62);s.add(k,s.grad('radial',[(0,'#fffbe0'),(.55,glow),(1,dark)],cx=cx,cy=y0+w*.98,r=w*.52))
    for a in(-.115,.115):pass
    s.add(B(cx-w*.42,y0+h*.92,cx+w*.42,y0+h*.97),col);s.add(Polygon([(cx-w*.3,y0+h*.97),(cx+w*.3,y0+h*.97),(cx+w*.18,y0+h*1.06),(cx-w*.18,y0+h*1.06)]),col);s.add(circle(cx,y0+h*1.1,w*.05),col)
# --- Central Asian horn motif
def spiral(x,y,r,turns,a0,w0,w1,sgn=1,n=90):
    t=np.linspace(0,1,n);a=a0+sgn*T*turns*t;rr=r*(1-t*.86);c=np.c_[x+rr*np.cos(a),y+rr*np.sin(a)];g=np.gradient(c,axis=0);L=np.hypot(*g.T)[:,None];nn=np.c_[-g[:,1],g[:,0]]/L;w=(w0+(w1-w0)*t)[:,None]/2
    return U([Polygon(np.r_[c+nn*w,(c-nn*w)[::-1]]).buffer(0),circle(*c[-1],w1*.72),circle(*c[0],w0/2)])
def band(pts,w):return LineString(pts).buffer(w/2,join_style=1,cap_style=1)
