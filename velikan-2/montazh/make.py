import json,os,subprocess as sp,sys,math
from PIL import Image,ImageDraw,ImageFilter
out=sys.argv[1]; A=float(sys.argv[2]) if len(sys.argv)>2 else 0; Z=float(sys.argv[3]) if len(sys.argv)>3 else 107.58; FPS=24; W,H=1080,1920
G=json.load(open('caps.json')); m=json.load(open('caps/map.json')); I={k:Image.open(f'caps/{v}.png').convert('RGBA') for k,v in m.items()}; TT=Image.open('caps/title.png').convert('RGBA')
S=[('suspense',0,.7),('steps',.2,.6),('crowd',.6,.25),('whoosh',2.3,.5),('steps',3.7,.8),('suspense',5.95,1),('crowd',6.2,.45),('crowd',7.6,.5),('barrel',8.6,.8),('bush',10.2,.8),('stone',11.6,.9),('pop',12.45,.5),('whoosh',13.5,.35),('whoosh',15.3,.35),('whoosh',16.9,.5),('wind',18.5,.35),('boil',21.9,.4),('pop',24.8,.8),('pop',26.4,.9),('cheer',27.2,.6),('steps',29.1,.7),('bell',30.5,.7),('crowd',31.4,.5),('stretch',32.8,.8),('stretch',33.5,.6),('whoosh',34.9,.6),('suspense',36.75,1),('pop',37.45,.5),('wind',38.7,.5),('bite',38.8,.8),('bite',39.25,.7),('wind',41,.4),('pop',43.15,.7),('whoosh',44.5,.5),('ding',45.6,.5),('cheer',48.0,.6),('whoosh',51.3,.4),('ding',53.6,.4),('whoosh',54.7,.5),('boil',56.1,.6),('rumble',57.4,.7),('pop',59.1,.3),('crowd',65.3,.5),('rumble',66.2,1),('steps',68.3,.9),('steps',69.6,.9),('catapult',70.85,.8),('catapult',71.15,.7),('catapult',71.45,.7),('bonk',72.95,1),('splat',74.0,1),('suspense',75.75,1),('whoosh',77.6,.5),('cricket',80.8,.9),('splash',83.7,1),('burst',84.5,.9),('crowd',86.3,.35),('whoosh',86.4,.5),('stone',90.1,.8),('whoosh',90.8,.6),('erupt',92.35,1),('cheer',94,.5),('ding',94.1,.4),('hammer',97,.6),('sob',100.2,.55),('sob',101.2,.35),('pop',102.1,.4),('pop',106.0,.6)]
def frame(t):
    n=min(int(t*12+1e-6),1290); f=f'film/{n:05d}.png'
    if 37.2<=t<37.9:
        im=Image.new('RGB',(W,H),(4,4,7)); d=ImageDraw.Draw(im); q=t-37.2; bl=.08 if .28<q<.36 or .46<q<.52 else 1; lx=18*math.sin(q*9)
        for x in(430,650): h=95*bl; d.ellipse((x-62,820-h,x+62,820+h),fill=(245,245,240)); bl==1 and d.ellipse((x-24+lx,790,x+24+lx,856),fill=(10,8,8)); bl==1 and d.ellipse((x-14+lx,800,x+2+lx,816),fill=(255,255,255))
    else:
        im=(Image.open(f).convert('RGB') if os.path.exists(f) else Image.new('RGB',(540,960),(60,60,60))).resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,55,2))
        if 36.85<t<37.2: im=Image.eval(im,lambda v:int(v*(37.2-t)/.35))
        if t>107.2: im=Image.eval(im,lambda v:int(v*max(0,(107.58-t)/.38)))
    if t<2.2:
        a=min(1,t/.22); s=1+1.9*(a-1)**3+.9*(a-1)**2; s=max(.05,s)*(1 if t<2.0 else (2.2-t)/.2+.001); q=TT.resize((max(1,int(980*s)),max(1,int(420*s))),Image.BICUBIC); im.paste(q,((W-q.width)//2,250-q.height//2),q)
    for k,a,b in G:
        if a<=t<b:
            q=I[k]; s=.72+.28*min(1,(t-a)/.09)+(.06*math.sin(math.pi*min(1,(t-a)/.16))); q=q.resize((int(1080*s),int(300*s)),Image.BICUBIC); im.paste(q,((W-q.width)//2,(1610 if 11.2<=t<12.95 else 1530)-q.height//2),q); break
    return im
if __name__=='__main__':
    inp=['-ss',str(A),'-t',str(Z-A),'-i','golos/ref.mp3']; fl=['[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.0,apad[v]']; mix='[v]'; n=1
    for k,t,v in S:
        if A<=t<Z: n+=1; inp+=['-i',f'sfx/{k}.mp3']; d=int((t-A)*1000); fl.append(f'[{n}:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-20:TP=-3,aresample=44100,volume={v*.75},adelay={d}|{d}[s{n}]'); mix+=f'[s{n}]'
    fl.append(f'{mix}amix=inputs={n}:normalize=0:duration=longest,alimiter=limit=.8:level=0,atrim=0:{Z-A}[a]')
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*inp,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(Z-A),'-movflags','+faststart',out],stdin=sp.PIPE)
    for i in range(int(round((Z-A)*FPS))): p.stdin.write(frame(A+i/FPS).tobytes())
    p.stdin.close(); print('rc',p.wait())
