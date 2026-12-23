import subprocess,sys
A='/home/claude/runner-factory/snake/public/audio/'
V={'duck':('3AM_Duck_Telegram',19.6,[('tap',1.35,.8),('coin',1.7,1),('hit',1.7,1),('punch',1.72,.8),('tap',3.5,.9),('hit',3.6,.6),('tap',4.6,.9),('tap',5.6,.9),('punch',5.6,.8),('fail',6.6,.8),('whoosh',7.7,1),('whoosh',8.2,.9),('good',8.8,.5),('tap',9.3,.8),('tap',10.25,.9),('whoosh',10.6,.35),('tierup',12.9,.5),('tap',14.1,.8),('win',14.2,.45),('coin',16.6,1),('coin',17.05,1),('coin',17.5,1),('hit',16.6,.6),('punch',17.5,.9),('fail',18.0,.6)],
 "between(t,1.7,8.7)+between(t,9.2,12.2)+gt(t,16.5)",3.6,[(0,1.6),(8.8,12.4)]),
'gran':('Grandma_Comma_Telegram',18.6,[('tap',0,.8),('punch',1,1),('hit',1,.6),('tap',3.3,.9),('bad',4.1,.9),('hit',5.6,1),('punch',5.62,.8),('tap',6.5,.8),('fail',6.6,.7),('whoosh',7.4,1),('whoosh',7.85,.9),('good',8.4,.5),('tap',9.05,.9),('tap',9.9,.9),('coin',10.6,.9),('tierup',11.1,.6),('tap',12,.9),('win',12.1,.5),('tap',14.2,.9),('punch',16,1),('hit',16,.7),('hit',16.7,1),('bad',16.75,.6)],
 "between(t,5.6,8.3)+gt(t,16)",5.6,[])}
n=sys.argv[1];out,D,ev,mute,rum,snore=V[n]
inp=['-i',n+'_v.mp4','-i',A+'music.mp3'];ST='aresample=48000,aformat=channel_layouts=stereo'
f=[f"[1:a]{ST},atrim=0:{D},volume='if({mute},0,0.16)':eval=frame[m]",f"sine=f=62:d=2:r=48000,tremolo=f=9:d=0.6,afade=t=out:st=1.4:d=0.6,volume=0.45,aformat=channel_layouts=stereo,adelay={int(rum*1000)}:all=1[r]"];L='[m][r]';k=2
# snoring: slow swells of low noise
for i,(a,b) in enumerate(snore):
    f.append(f"anoisesrc=d={b-a}:c=brown:a=0.9:r=48000:seed={i+4},lowpass=f=420,tremolo=f=22:d=0.7,volume='0.75*pow(max(0,sin(2*PI*0.42*(t+0.1))),1.5)':eval=frame,aformat=channel_layouts=stereo,adelay={int(a*1000)}:all=1[s{i}]");L+=f'[s{i}]';k+=1
for i,(s,t,v) in enumerate(ev):
    inp+=['-i',A+s+'.mp3'];f.append(f"[{i+2}:a]{ST},atrim=0:2.5,volume={v},adelay={int(t*1000)}:all=1[e{i}]");L+=f'[e{i}]'
f.append(f"{L}amix=inputs={len(ev)+k}:normalize=0:duration=longest,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(D),out+'.mp4'],check=True)
