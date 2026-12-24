import sys,importlib,numpy as np;sys.argv=['x']
from kit import *
for n in('fuelcell','harmonic','heatx','scroll','column','dam'):
    s=importlib.import_module(n)
    def fr(f):
        q=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(q);s.draw(c,f);return np.frombuffer(bytes(q.get_data()),np.uint8).astype(int)
    a=fr(0.);e=np.abs(fr(1.)-a);print(n,'pixels off at the seam: %.5f%%'%(100*(e>24).mean()),'ordinary step %.3f%%'%(100*(np.abs(fr(1/N)-a)>24).mean()))
