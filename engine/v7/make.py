"""python3 make.py VIDEO voice|preview|render|comp  (VIDEO = module name, e.g. s01_goldvault)
Work dir: $BIS_WORK (default /tmp/bis7)/VIDEO. Kokoro files (Apache-2.0) are downloaded into $BIS_WORK on first use."""
import sys,os,json,importlib,subprocess,time,math,urllib.request
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
WORK=os.environ.get('BIS_WORK','/tmp/bis7'); FPS=24
def voice(mod,d):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    b='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
    for f in ('kokoro-v1.0.onnx','voices-v1.0.bin'):
        if not os.path.exists(f'{WORK}/{f}'): urllib.request.urlretrieve(b+f,f'{WORK}/{f}')
    k=Kokoro(f'{WORK}/kokoro-v1.0.onnx',f'{WORK}/voices-v1.0.bin'); out=[];T=0;A=[]
    for i,(txt,cap,fn,*pad) in enumerate(mod.LINES):
        s,sr=k.create(txt,voice=getattr(mod,'VOICE','am_michael'),speed=getattr(mod,'SPEED',1.12),lang='en-us')
        e=np.where(np.abs(s)>.012)[0]; s=s[max(0,e[0]-480):e[-1]+1200]
        n=math.ceil((len(s)/sr+(pad[0] if pad else .10))*FPS); buf=np.zeros(int(n/FPS*sr)+1,'f4'); buf[:min(len(s),len(buf))]=s[:len(buf)]; buf=buf[:int(round((T+n)/FPS*sr))-int(round(T/FPS*sr))]
        A.append(buf); out.append(dict(i=i,f0=T,n=n,speech=len(s)/sr,cap=cap,fn=fn)); T+=n
    sf.write(d+'/voice.wav',np.concatenate(A),sr); json.dump(out,open(d+'/shots.json','w'),indent=1); print('total s',T/FPS)
    for o in out: print(o['i'],o['n'],o['cap'])
def build(mod,sh):
    import kit
    getattr(mod,sh['fn'])(sh['n']); kit.setup_render(*getattr(mod,'RES',(540,960)),getattr(mod,'SPP',4))
def preview(mod,d,shots,only):
    import bpy
    from PIL import Image
    for sh in shots:
        if only and str(sh['i']) not in only: continue
        build(mod,sh); s=bpy.context.scene; ims=[]
        for u in (0,.5,.97):
            s.frame_set(int(sh['n']*u)); s.render.filepath=f"{d}/p{sh['i']}_{int(u*100)}.jpg"; t=time.time(); bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).copy()); print('T',sh['i'],u,round(time.time()-t,1),flush=True)
        W=Image.new('RGB',(sum(i.width for i in ims)//2,ims[0].height//2)); x=0
        for i in ims: W.paste(i.resize((i.width//2,i.height//2)),(x,0)); x+=i.width//2
        W.save(f"{d}/prev{sh['i']}.jpg")
def render(mod,d,shots,only):
    import bpy
    for sh in shots:
        if only and str(sh['i']) not in only: continue
        miss=[f for f in range(sh['n']) if not os.path.exists(f"{d}/f{sh['f0']+f:05d}.jpg")]
        if not miss: continue
        build(mod,sh); s=bpy.context.scene; t=time.time()
        for f in miss:
            s.frame_set(f); p=f"{d}/f{sh['f0']+f:05d}.jpg"; s.render.filepath=p[:-4]+'_tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'_tmp.jpg',p)
        print('SHOT',sh['i'],len(miss),round((time.time()-t)/len(miss),2),'s/frame',flush=True)
def comp(mod,d,shots,out):
    from PIL import Image,ImageDraw,ImageFont
    import sound
    F=ImageFont.truetype(HERE+'/../../fonts/Inter-Black.otf',92); YEL=(255,214,10)
    chunks=[]
    for sh in shots:
        w=sh['cap'].split(); g=[];cur=[]
        for x in w:
            cur.append(x)
            if len(' '.join(cur).replace('*',''))>=11 or len(cur)==3 or x[-1] in '.,?!': g.append(cur);cur=[]
        if cur: g.append(cur)
        tot=sum(len(' '.join(c))+2 for c in g); t=sh['f0']/FPS+.02
        for c in g:
            dt=(len(' '.join(c))+2)/tot*(sh['speech']-.05); chunks.append((t,t+dt,c)); t+=dt
        chunks[-1]=(chunks[-1][0],(sh['f0']+sh['n'])/FPS,chunks[-1][2])
    def cap(words,k):
        L=Image.new('RGBA',(1080,360),(0,0,0,0)); D=ImageDraw.Draw(L); f=F
        tx=[x.replace('*','').upper() for x in words]; W=lambda:sum(D.textlength(a,font=f) for a in tx)+26*(len(tx)-1)
        while W()>940: f=ImageFont.truetype(F.path,f.size-4)
        x=540-W()/2
        for a,o in zip(tx,words): D.text((x,180),a,font=f,fill=YEL if '*' in o else (255,255,255),anchor='lm',stroke_width=9,stroke_fill=(0,0,0)); x+=D.textlength(a,font=f)+26
        if k<1: z=.82+.18*k; L=L.resize((int(1080*z),int(360*z)),Image.BICUBIC)
        return L
    N=shots[-1]['f0']+shots[-1]['n']
    sound.make(mod,d,shots,N/FPS)
    af='loudnorm=I=-14:TP=-2:LRA=9,aresample=48000'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-i',d+'/mix.wav','-af',af,'-c:v','libx264','-preset','slow','-crf','18','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    yy,xx=np.mgrid[0:1920,0:1080]; vig=(1-.30*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2,0,1.3)**1.5)[...,None].astype('f4')
    for f in range(N):
        im=Image.open(f'{d}/f{f:05d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS)
        a=np.asarray(im).astype('f4')/255
        a=np.clip(a*1.10,0,1); g=a.mean(2,keepdims=True); a=np.clip(g+(a-g)*1.22,0,1); a=np.clip(a+.10*(a-.45)*(1-abs(2*a-1)),0,1)*vig   # grade
        im=Image.fromarray((np.clip(a,0,1)*255).astype('u1')); t=f/FPS
        for t0,t1,c in chunks:
            if t0<=t<t1: L=cap(c,min(1,(t-t0)*FPS/3+.2)); im.paste(L,(540-L.width//2,1320-L.height//2),L); break
        p.stdin.write(np.asarray(im).tobytes())
    p.stdin.close(); p.wait(); print('wrote',out)
if __name__=='__main__':
    v,cmd,*a=sys.argv[1:]; mod=importlib.import_module(v); d=f'{WORK}/{v}'; os.makedirs(d,exist_ok=True)
    if cmd=='voice': voice(mod,d)
    else:
        shots=json.load(open(d+'/shots.json'))
        if cmd=='preview': preview(mod,d,shots,a)
        if cmd=='render': render(mod,d,shots,a)
        if cmd=='comp': comp(mod,d,shots,a[0])
