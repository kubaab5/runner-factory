import numpy as np,wave
sr=48000;D=36;n=sr*D;t=np.arange(n)/sr;L=np.zeros(n);R=np.zeros(n);rng=np.random.default_rng(2)
nt=lambda m:440*2**((m-69)/12)
ch=[[45,52,57,60,64],[41,48,57,60,65],[48,55,60,64,67],[43,50,59,62,67]]
for i in range(9):  # 4 s chords, soft overlap
    s=i*4;e=np.clip((t-s+.6)/1.6,0,1)*np.clip((s+5.2-t)/1.6,0,1)
    if not e.any():continue
    e=e*e*(3-2*e)
    for j,m in enumerate(ch[i%4]):
        f=nt(m);p=rng.uniform(0,6);w=sum(np.sin(2*np.pi*f*k*t+p*k)/k**2.2 for k in(1,2,3));a=.09 if j else .14
        L+=e*w*a*(1-.1*j);R+=e*np.roll(w,int(.011*sr*(j+1)))*a*(.6+.1*j)
def pluck(at,m,v):
    i=int(at*sr);k=min(n-i,int(1.6*sr));x=np.arange(k)/sr;w=(np.sin(2*np.pi*nt(m)*x)+.3*np.sin(4*np.pi*nt(m)*x))*np.exp(-x*4.2)*v;L[i:i+k]+=w;R[i:i+k]+=w*.8
for b in range(26,68):  # quiet pulse while the chart runs
    if 13.5<b*.5<26:pluck(b*.5,ch[int(b*.5//4)%4][2+b%3]+12,.05)
for at,m,v in[(.7,69,.12),(4.5,72,.1),(6.6,67,.1),(10.9,64,.12),(16.7,72,.12),(28.2,76,.16),(28.4,79,.13),(31.3,69,.1)]:pluck(at,m,v)
for at in(13.8,26.4):  # low swell
    i=int(at*sr);k=int(1.2*sr);x=np.arange(k)/sr;w=np.sin(2*np.pi*(70-20*x)*x)*np.exp(-x*3)*.35;L[i:i+k]+=w;R[i:i+k]+=w
f=np.clip(t/.8,0,1)*np.clip((D-t)/1.8,0,1);o=np.stack([L*f,R*f],1);o/=abs(o).max()/.8
w=wave.open('pad.wav','wb');w.setparams((2,2,sr,0,'NONE',''));w.writeframes((o*32767).astype('<i2').tobytes())
