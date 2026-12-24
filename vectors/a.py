from v import *
random.seed(4)
def ramadan():
    W,H=5000,5000;s=S(W,H);s.o.append(f'<rect width="{W}" height="{H}" fill="'+s.grad('linear',[(0,'#0b1d4a'),(.6,'#143a78'),(1,'#1c5a86')],x1=0,y1=0,x2=0,y2=H)+'"/>')
    G=s.grad('linear',[(0,'#fbe6a2'),(.5,'#e0b04a'),(1,'#b67c22')],x1=0,y1=0,x2=W,y2=H)
    F,b,_=star('488',500,math.radians(67.5),16,0,0,W,H)
    a=arch(560,420,3880,4700);out=s.R.difference(a)
    s.group('pattern');s.add(out,'#0a1a42');[s.add(f.intersection(out),q) for f,q in zip(F,['#12306b','#0f2a5e','#1b4a8f','#2a66b0'])];s.add(b.intersection(out),G);s.end()
    s.group('arch');s.add(a.buffer(95,join_style=2).difference(a),G);s.add(a.buffer(-55).difference(a.buffer(-80)),G);s.end()
    I=a.buffer(-80)
    s.group('sky');s.add(circle(3150,1720,1150).intersection(I),s.grad('radial',[(0,'#ffe9a8',.38),(1,'#ffe9a8',0)],cx=3150,cy=1720,r=1150));s.add(crescent(3120,1720,620,.83,.32,-.16),G)
    for _ in range(70):
        x,y=random.uniform(700,4300),random.uniform(700,3100)
        if I.contains(Point(x,y).buffer(60)) and Point(x,y).distance(Point(3120,1720))>760:s.add(nstar(x,y,random.uniform(12,44),4,.22),'#ffeeb8')
    s.end()
    s.group('city')
    for col,yb,L in(('#1d4f86',4300,[(900,620),(1700,820),(2650,700),(3500,860),(4200,560)]),('#123766',4560,[(1250,760),(2500,1180),(3750,760)])):
        g=[B(0,yb,W,H)]
        for x,w in L:g+=[dome(x,yb-w*.32,w),B(x-w*.5,yb-w*.32,x+w*.5,yb+20)]
        for x,h in(((1300,1000),(3080,1050),(3900,950)) if yb==4300 else ((1740,1560),(3260,1560),(820,1050),(4180,1050))):g.append(minaret(x,yb,92 if yb==4300 else 124,h))
        s.add(U(g).intersection(I),col)
    win=[]
    for x,w in((1250,760),(2500,1180),(3750,760)):
        for k in range(-3,4):win.append(arch(x+k*w*.13-w*.035,4560-w*.24,w*.07,w*.2))
    s.add(U(win).intersection(I),'#ffd878');s.add(B(0,4560,W,H).intersection(I),'#0c2750')
    s.end()
    s.group('lanterns')
    for x,y,w,t in((1330,1650,520,930),(1960,1020,400,620),(3960,2350,430,1000)):
        top=min(p[1] for p in LineString([(x,0),(x,H)]).intersection(I).coords);lantern(s,x,y,w,top,G,'#ffcf5c','#d98a2b',2)
    s.end();s.save('ramadan-night-arch.svg')
def eid():
    W,H=6000,4000;s=S(W,H,'#fbf5e6');gr,gd,cr='#0f6b5c','#c99a3b','#fbf5e6'
    F,b,_=star('31212',620,math.radians(62),12,0,0,W,H);s.group('pattern');s.add(b,'#eadfc2');s.add(F[0],'#f5ecd4');s.end()
    s.group('panel');c=ogee(3000,0,10,10)
    p=Polygon(bez((900,2000),(900,1100),(1500,1250),(1700,600))+[(3000,430)]+[(6000-x,y) for x,y in bez((900,2000),(900,1100),(1500,1250),(1700,600))[::-1]]+[(x,4000-y) for x,y in []]);q=A.scale(p,1,-1,origin=(3000,2000));P=U([p,q]).buffer(1)
    s.add(P.buffer(120),gd);s.add(P.buffer(95),gr);s.add(P.buffer(48),gd);s.add(P.buffer(34),cr);s.end()
    s.group('corners')
    for sx in(1,-1):
        for sy in(1,-1):
            C_=U([circle(0,0,1050)]);t=lambda g:A.translate(A.scale(g,sx,sy,origin=(0,0)),0 if sx>0 else W,0 if sy>0 else H)
            F2,b2,_=star('4612',760,math.radians(66),12,0,0,1100,1100);K=C_.intersection(B(0,0,1100,1100))
            s.add(t(K.buffer(46)),gd);s.add(t(K.buffer(30)),gr);[s.add(t(f.intersection(K)),q) for f,q in zip(F2,['#17806e','#0b574a','#e6bf62','#1d9480'])];s.add(t(b2.intersection(K)),gd)
    s.end()
    s.group('ornament');s.add(crescent(3000,1010,250,.82,.34,-.15),gd);s.add(nstar(3120,990,92,8,.62,0),gd)
    x=0
    for k in range(-6,7):s.add(nstar(3000+k*150,3080,52 if k%2==0 else 28,8,.6,0),gd if k%2==0 else gr)
    s.end();s.group('lanterns')
    for x,y,w in((1330,560,330),(1330+3340,560,330)):lantern(s,x,y,w,0,gd,'#fff0b0','#f0b445',2)
    s.end();s.save('eid-frame-cream-emerald.svg')
def nine():
    n=3;c=1500;gap=170;W=n*c+(n+1)*gap;s=S(W,W,'#ffffff')
    P=[('488',375,67.5,11,['#0f4c5c','#1b6f82','#e8b94f','#fbf3dc']),('666',300,60,10,['#7a1f3d','#a3324f','#f2c879','#fdf4e3']),('31212',430,75,8,['#123c2f','#1f6b4f','#d9a93f','#f4efd9']),
       ('4612',750,72,9,['#1d2c5e','#31539b','#f0c24b','#eaf0fb']),('488',300,52,13,['#c8553d','#f28f3b','#fff3dd','#588b8b']),('31212',430,52,11,['#2d3047','#93b7be','#e0ca3c','#f1fffa']),
       ('666',250,38,12,['#264653','#2a9d8f','#e9c46a','#f4a261']),('4612',750,52,12,['#5b2a86','#7785ac','#f6d55c','#efeaf6']),('488',375,45,10,['#0b132b','#1c2541','#5bc0be','#e8f7f7'])]
    for i,(k,L,a,w,col) in enumerate(P):
        x,y=gap+(i%n)*(c+gap),gap+(i//n)*(c+gap);F,b,(tw,th)=star(k,L,math.radians(a),w,x,y,c,c);s.group(f'pattern-{i+1}');s.add(B(x,y,x+c,y+c),col[0]);[s.add(f,[col[1],col[0],col[3]][j%3]) for j,f in enumerate(F)]
        s.add(b,col[2]);s.end()
    s.save('islamic-geometric-patterns-set.svg')
def seamless():
    L=1000;t=L*math.sqrt(3);n=5;W=n*L;H=round(3*t);s=S(W,H,'#0a3d3a')
    F,b,_=star('4612',L,math.radians(69),18,0,0,W,3*t);[s.add(f,q) for f,q in zip(F,['#0e5a53','#137267','#0a3d3a','#e5b852','#1a8a7c','#f3d58a'])];print('faces',len(F));s.add(b,'#d9a441');s.add(b.buffer(-6),'#fbe3a0');s.save('seamless-emerald-gold-star.svg')
ramadan();eid();nine();seamless()
