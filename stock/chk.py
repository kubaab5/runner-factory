import cv2,numpy as np
for n in('steam-power-plant-cycle','hydraulic-system','lithium-ion-battery'):
    v=cv2.VideoCapture(n+'-preview.mp4');F=[]
    while 1:
        ok,f=v.read()
        if not ok:break
        F.append(cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA).astype(np.int16))
    d=[np.abs(F[i]-F[i-1]).mean() for i in range(len(F))]
    print(n,len(F),'seam %.2f'%d[0],'median %.2f max %.2f at %d'%(np.median(d[1:]),max(d[1:]),1+int(np.argmax(d[1:]))))
