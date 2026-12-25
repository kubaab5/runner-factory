import sys,re,difflib,importlib.util as u
def load(n,p): s=u.spec_from_file_location(n,p);m=u.module_from_spec(s);s.loader.exec_module(m);return m
e=load('v','/home/claude/voice/src/engine.py');c=load('c','/home/claude/captions/src/engine.py')
T={'a':"Fresh bread smells best in the morning. Mix the flour, water and salt, then wait one hour.",'b':"Fresh bread smells best in the morning. Mix the flour, water and salt, then wait one hour.",'e':"El pan fresco huele mejor por la mañana. Mezcla la harina, el agua y la sal, y espera una hora.",'f':"Le pain frais sent meilleur le matin. Mélangez la farine, l'eau et le sel, puis attendez une heure.",'i':"Il pane fresco profuma di più al mattino. Mescola la farina, l'acqua e il sale, poi aspetta un'ora.",'p':"O pão fresco cheira melhor de manhã. Misture a farinha, a água e o sal, e espere uma hora."}
N=lambda s:re.findall(r'\w+',s.lower())
for v in e.VOICES:
    t=T[v[0]];s,d=e.speak(e.script(t,v),'/tmp/q.raw');e.encode('/tmp/q.raw','/tmp/q.mp3');h=c.text(c.transcribe('/tmp/q.mp3'));r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();print(v,round(d,1),round(r,2),'' if r>.97 else h)
# hard inputs
for t in ["","   \n ","!!! ...","Hi","A"*700,"word "*200,"Costs $3.50, i.e. 20% off. Visit example.com at 7:30 p.m. J. K. Smith said “yes!” Then left.","[pause] [pause 99] ok [pause 1.2.3] end","Note: this is not a speaker.\nAnna: hello","**Anna:** bold name"]:
    p=e.script(t,'af_heart',{'Anna':'bf_emma'});print(repr(t[:40]),e.size(p),p[:4] if len(p)<9 else len(p))
    if e.size(p):
        s,d=e.speak(p,'/tmp/q.raw',1.2);e.srt(s);print('   ',round(d,1))
for bad in ['x','../a']:
    try:e.voice(bad)
    except e.InputError as x:print('ok',str(x)[:40])
