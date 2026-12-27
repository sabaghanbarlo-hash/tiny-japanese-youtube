import sys,os,math,subprocess,asyncio,importlib,tempfile,functools
import numpy as np, edge_tts
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SR=1920,1080,24,48000
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F=functools.lru_cache(None)(lambda s:ImageFont.truetype(FONT,s,index=0))
C=dict(green=((22,176,96),(12,128,68),(10,30,20)),white=((255,255,255),(196,200,220),(24,22,50)),
 yellow=((255,208,40),(208,160,10),(40,30,0)),pink=((235,62,150),(172,36,106),(255,255,255)),
 blue=((40,160,235),(20,112,176),(255,255,255)),orange=((245,135,35),(186,94,12),(35,18,0)))

@functools.lru_cache(None)
def chip(text,color,sub,size):
    fill,edge,ink=C[color]; f,g=F(size),F(max(30,int(size*.46)))
    tw=int(f.getlength(text))+int(size*.9); lines=sub.split('\n') if sub else []; sw=int(max(g.getlength(x) for x in lines))+36 if sub else 0
    w=max(tw,sw)+8; bh=int(size*1.55); sh=int(g.size*1.35*len(lines)+g.size*.3) if sub else 0
    im=Image.new('RGBA',(w,bh+sh+22),(0,0,0,0)); d=ImageDraw.Draw(im); x=(w-tw)//2
    d.rounded_rectangle((x,10,x+tw,bh+10),18,fill=edge); d.rounded_rectangle((x,0,x+tw,bh),18,fill=fill)
    d.text((w/2,bh/2),text,font=f,fill=ink,anchor='mm')
    if sub:
        d.rounded_rectangle(((w-sw)//2,bh+16,(w+sw)//2,bh+16+sh),14,fill=(255,255,255))
        for i,x in enumerate(lines): d.text((w/2,bh+16+g.size*(.82+1.35*i)),x,font=g,fill=(24,22,50),anchor='mm')
    return im

def grad(a,b):
    t=np.linspace(0,1,H)[:,None,None]
    return Image.fromarray(np.repeat((np.array(a)*(1-t)+np.array(b)*t).astype(np.uint8),W,1),'RGB')

@functools.lru_cache(None)
def background(kind):
    if kind=='intro':
        im=grad((255,244,170),(255,226,130)); d=ImageDraw.Draw(im,'RGBA')
        for x,y,r in ((150,200,190),(1700,330,130),(1250,760,90),(720,120,60)): d.ellipse((x-r,y-r,x+r,y+r),fill=(255,205,70,70))
        d.rectangle((0,900,W,H),fill=(247,181,80)); return im
    if kind=='class':
        im=grad((100,40,235),(70,25,170)); d=ImageDraw.Draw(im)
        d.rounded_rectangle((580,110,1880,880),24,fill=(42,18,110),outline=(120,80,220),width=14)
        d.rectangle((0,900,W,H),fill=(48,20,120))
        d.line((250,0,250,80),fill=(30,10,70),width=8); d.pieslice((180,70,320,210),180,360,fill=(255,208,90))
        return im
    im=grad((45,85,225),(120,180,250)); d=ImageDraw.Draw(im)
    for x in range(0,W,150):
        h=150+(x*7%130); d.rectangle((x,720-h,x+110,800),fill=(120,160,235)); d.polygon((x,720-h,x+55,670-h,x+110,720-h),fill=(100,140,220))
    for x,y,r,c in ((250,1150,500,(105,200,95)),(1050,1250,620,(125,212,105)),(1800,1150,520,(95,190,90))): d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    d.rectangle((0,880,W,H),fill=(72,155,85))
    d.rectangle((1580,610,1880,890),fill=(255,240,200)); d.rectangle((1700,730,1800,890),fill=(50,120,160)); d.rectangle((1610,730,1675,810),fill=(190,230,250))
    d.polygon((1540,640,1730,540,1920,640),fill=(70,60,90)); d.rectangle((1600,625,1860,700),fill=(190,55,60)); d.text((1730,662),'喫茶さくら',font=F(36),fill='white',anchor='mm')
    d.rectangle((1500,680,1520,890),fill=(120,80,60))
    for x,y in ((1510,640),(1460,690),(1555,690),(1510,700)): d.ellipse((x-55,y-50,x+55,y+50),fill=(255,180,205))
    return im

def cloud(d,x,y,s):
    for dx,dy,r in ((0,0,38),(45,-20,52),(100,0,36)): d.ellipse((x+dx*s-r*s,y+dy*s-r*s,x+dx*s+r*s,y+dy*s+r*s),fill=(255,255,255))

def decode(path):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32)

async def speak(voice,text,rate,path):
    for i in range(4):
        try: return await edge_tts.Communicate(text,voice,rate=rate).save(path)
        except Exception:
            if i==3: raise
            await asyncio.sleep(3)

def ease(t):
    t=min(1,max(0,t))-1; return 1+2.7*t**3+1.7*t**2

def stamp(x): return f'{int(x//3600):02}:{int(x//60)%60:02}:{x%60:06.3f}'

def main(name,out):
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    L=importlib.import_module(name); os.chdir(root); sys.path[:0]=[root+'/story',root]
    import lesson as E
    tmp=tempfile.mkdtemp(); audio=[]; subs=[]; t=0.0; beats=[]
    def silence(s):
        nonlocal t
        audio.append(np.zeros(int(s*SR),np.float32)); t+=len(audio[-1])/SR
    for bi,b in enumerate(L.BEATS):
        start=t; marks=[]; talk=[]; silence(.4)
        for si,(who,text,*cap) in enumerate(b['say']):
            if who=='pause': marks.append(t); silence(float(text)); continue
            p=f'{tmp}/{bi}_{si}.mp3'
            voice,rate={'e':(L.NARRATOR,'-4%'),'n':(L.NATIVE,'-20%'),'f':(L.FRIEND_VOICE,'-15%')}[who]
            asyncio.run(speak(voice,text,rate,p)); a=decode(p)
            marks.append(t); end=t+len(a)/SR; talk.append((t,end,who=='f')); subs.append((t,end,cap[0] if cap else text)); audio.append(a); t=end; silence(.3)
        silence(.5); beats.append(dict(b,start=start,end=t,marks=marks,talk=talk))
    open(out[:-4]+'.vtt','w').write('WEBVTT\n\n'+''.join(f'{stamp(a)} --> {stamp(b)}\n{x}\n\n' for a,b,x in subs))
    a=np.concatenate(audio); np.clip(a,-1,1).tofile(f'{tmp}/a.f32')
    hop=SR//FPS; env=[np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a),hop)]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','-',
      '-f','f32le','-ar',str(SR),'-ac','1','-i',f'{tmp}/a.f32','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    bi=0
    for n in range(int(t*FPS)):
        now=n/FPS
        while bi<len(beats)-1 and now>=beats[bi]['end']: bi+=1
        b=beats[bi]; age=now-b['start']; fr=background(b['scene']).copy(); d=ImageDraw.Draw(fr)
        if b['scene']=='street':
            for x,y,s in ((100,150,1),(800,90,.7),(1500,200,1.2)): cloud(d,(x+now*12)%(W+200)-150,y,s)
        step=min(56,1200//len(beats))
        for i in range(len(beats)):
            x=1880-(len(beats)-i)*step; d.ellipse((x,30,x+step*2//3,30+step*2//3),fill=(22,176,96) if i<=bi else (255,255,255))
        cur=[f for s,e,f in b['talk'] if s<=now<e]; lvl=env[min(n,len(env)-1)]
        m=0 if lvl<.012 else (1 if lvl<.07 else 2)
        friend=b.get('friend'); hm=m if cur and not cur[0] else 0; fm=m if cur and cur[0] else 0
        walking=age<.8 and (bi==0 or beats[bi-1]['scene']!=b['scene'])
        wave=b.get('wave') and age<2.4
        him=E.A.rig(L.HOST,hm,(now%3.4)<.12,b.get('expr','happy'),int(now*8)%4 if walking else 0,(1+int(now*6)%2) if wave else 0,.95,pose=None if walking or wave else b.get('pose'))
        bob=int(3*math.sin(now*3))
        def stand(im,x):
            d.ellipse((x+im.width//2-130,925,x+im.width//2+130,960),fill=(40,30,60))
            fr.paste(im,(x,945-im.getchannel('A').getbbox()[3]+bob),im)
        stand(him,int(60-(1-min(1,age/.8))*420) if walking else 60)
        right=1840
        if friend:
            stand(E.A.rig(friend,fm,(now%4.1)<.12,'happy',0,0,.82),1450); right=1450
        left=640 if b['scene']=='class' else 580
        heights=[]; laid=[]
        for row in b['rows']:
            size=row[0]['size']
            while True:
                ims=[chip(c['t'],c['c'],c['s'],size) for c in row]
                wid=sum(i.width for i in ims)+24*(len(ims)-1)
                if wid<=right-left or size<=30: break
                size-=4
            laid.append((ims,wid,row)); heights.append(max(i.height for i in ims))
        y=max(110,int(490-(sum(heights)+24*(len(heights)-1))/2))
        for (ims,wid,row),h in zip(laid,heights):
            x=left+(right-left-wid)//2
            for im,c in zip(ims,row):
                when=b['marks'][c['at']] if c['at']<len(b['marks']) else b['start']
                if now>=when:
                    s=max(.05,ease((now-when)/.35)); q=im if s==1 else im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))))
                    fr.paste(q,(x+(im.width-q.width)//2,y+(im.height-q.height)//2),q)
                x+=im.width+24
            y+=h+24
        small=fr.resize((1280,720),Image.BILINEAR)
        if n==int((beats[1]['end']-.2)*FPS): small.save(out[:-4]+'.thumbnail.png')
        p.stdin.write(small.tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('ffmpeg failed')
    print('done',out,round(t,1),'s')
if __name__=='__main__':
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); main(sys.argv[1],os.path.abspath(sys.argv[2]))
