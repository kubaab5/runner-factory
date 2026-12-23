import {createRequire} from 'node:module';import {spawn} from 'node:child_process';
const N=process.argv[2];const {chromium}=createRequire('/home/claude/runner-factory/snake/x.js')('@playwright/test');
const b=await chromium.launch({executablePath:'/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell'});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.log(String(e));process.exit(1)});
await p.goto('file:///home/claude/tgvid/'+N+'.html');await p.waitForFunction('window.ok');
const N0=0;const shot=async(T,q)=>Buffer.from((await p.evaluate(([T,q])=>{draw(T);return c.toDataURL('image/jpeg',q)},[T,q])).split(',')[1],'base64');
const D=await p.evaluate('DUR');const fs=await import('node:fs');
if(process.argv[3]){for(const T of process.argv.slice(3))fs.writeFileSync(`f_${N}_${T}.jpg`,await shot(+T,.85))}
else{const f=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r','60','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',N+'_v.mp4'],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<D*60;i++){if(!f.stdin.write(await shot(i/60,.94)))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close();
