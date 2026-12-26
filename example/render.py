from draw import *
D=json.load(open('cues.json')); cues=D['cues']; TT=D['T']; FPS=30; N=int(TT*FPS)
S={'radio':radio(1),'street':street(),'lit':house('lit'),'dark':house('dark'),'dawn':house('dawn'),'off':radio(0),'clock':clock(),'man':man()}
S['radio2']=S['radio']; S['black']=(S['off']*.4).astype(np.uint8)
cam={'radio':(1,1.13,540,760),'street':(1.0,1.16,540,960),'lit':(1.02,1.2,400,1100),'dark':(1.2,1.22,400,1100),'dawn':(1.12,1,540,960),'radio2':(1.16,1.3,540,760),'off':(1.3,1.36,540,760),'clock':(1,1.12,380,960),'man':(1,1.3,540,1010),'black':(1.36,1.36,540,760)}
sc=[]
for q in cues:
    if not sc or sc[-1][0]!=q['sc']: sc.append([q['sc'],q['s']-.12])
sc[0][1]=0
for i,a in enumerate(sc): a.append(sc[i+1][1] if i+1<len(sc) else TT)
# radio clicks off at the end of the "switched off" line
off=[q for q in cues if q['x'].startswith('I switched')][0]['e']-.25
# captions
caps=[]
import re
for q in cues:
    ws=q['x'].split(); ch=[];cur=[]
    for w in ws:
        cur.append(w)
        if len(' '.join(cur))>=15 or re.search(r'[.,]$',w): ch.append(' '.join(cur));cur=[]
    if cur: ch.append(' '.join(cur))
    m=[]
    for x in ch:
        if m and len(x)<8 and not re.search(r'[.]$',m[-1]): m[-1]+=' '+x
        else: m.append(x)
    tot=sum(len(x)+3 for x in m); t=q['s']
    for i,x in enumerate(m):
        d=(q['e']-q['s'])*(len(x)+3)/tot; caps.append((t-.04,t+d+(.12 if i==len(m)-1 else -.04),x,q['v'])); t+=d
def capimg(x,v):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,260); c=C.Context(s); x=x.upper()
    c.select_font_face('Anton'); size=92 if v=='N' else 80; c.set_font_size(size)
    lines=[x]
    if c.text_extents(x)[2]>820:
        w=x.split(); b=min(range(1,len(w)),key=lambda i:abs(len(' '.join(w[:i]))-len(' '.join(w[i:])))); lines=[' '.join(w[:b]),' '.join(w[b:])]
    for i,l in enumerate(lines):
        e=c.text_extents(l); c.move_to(W/2-e[2]/2-e[0],105+i*115+(55 if len(lines)==1 else 0)); c.text_path(l); c.set_line_join(C.LINE_JOIN_ROUND)
        c.set_source_rgba(0,0,0,.9); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgb(*((1,1,1) if v=='N' else rgb('ffbe55'))); c.fill()
    a=np.frombuffer(s.get_data(),np.uint8).reshape(260,W,4); return a[:,:,2::-1].copy(),cv2.merge([255-a[:,:,3]]*3)
CI=[capimg(x,v) for _,_,x,v in caps]
yy,xx=np.mgrid[0:H,0:W]; r=np.hypot((xx-540)/760,(yy-900)/1250); vig=cv2.merge([(255*np.clip(1.12-.62*r**2.2,.2,1)).astype(np.uint8)]*3)
rng=np.random.default_rng(3); grain=[cv2.merge([cv2.resize(rng.normal(9,7,(H//2,W//2)).clip(0,40).astype(np.uint8),(W,H))]*3) for _ in range(6)]
def rainlayer(n,x0,x1,L,al,seed):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,1024); c=C.Context(s); random.seed(seed); c.set_line_width(2.5)
    for _ in range(n):
        x,y,l=random.uniform(x0,x1),random.uniform(0,1024),random.uniform(.6,1)*L
        for o in(0,-1024,1024): c.move_to(x,y+o); c.line_to(x-l*.05,y+o+l); c.set_source_rgba(.7*al,.85*al,1*al,al); c.stroke()
    return np.frombuffer(s.get_data(),np.uint8).reshape(1024,W,4)[:,:,2::-1].copy()
RN=rainlayer(150,395,685,70,.6,1); RW=rainlayer(130,0,W,90,.28,2)
def env(t,v):
    return any(q['v']==v and q['s']<=t<=q['e'] for q in cues)
def frame(i):
    t=i/FPS; name,a,b=next(z for z in sc if z[1]<=t<z[2] or z is sc[-1]); u=(t-a)/(b-a)
    img=S[name]
    if name=='off' and t<off: img=S['radio']
    if name in('radio','radio2') or (name=='off'):
        img=img.copy(); on=not(name=='off' and t>=off); talk=env(t,'R')
        nx=540+90*math.sin(t*.7)*(name=='radio')+(26*math.sin(t*31)*math.sin(t*9.3) if talk else 0)
        cv2.rectangle(img,(int((nx-3)*Z),int(650*Z)),(int((nx+3)*Z),int(815*Z)),(190,25,10) if on else (235,60,30) if talk else (90,30,20),-1)
    z0,z1,cx,cy=cam[name]; e=u*u*(3-2*u); z=z0+(z1-z0)*(e*.4+u*.6); k=z/Z
    cx=min(max(cx,540/z),W-540/z); cy=min(max(cy,960/z),H-960/z)
    f=cv2.warpAffine(img,np.float32([[k,0,540-cx*z],[0,k,960-cy*z]]),(W,H),flags=cv2.INTER_LINEAR if k>=.95 else cv2.INTER_AREA)
    if name=='street':
        l=np.roll(RN,int(t*1500)%1024,0); M=np.float32([[z,0,540-cx*z],[0,z,960-cy*z]])
        tall=np.zeros((H,W,3),np.uint8); tall[120:1144]=l; tall[1144:1170]=0; f=cv2.add(f,cv2.warpAffine(tall,M,(W,H)))
    if name in('lit','dark','man'):
        l=np.roll(RW,int(t*1700)%1024,0); f=cv2.add(f,np.vstack([l,l])[:H])
    fl=1.0
    if name in('radio','radio2'): fl=.93+.05*math.sin(t*23)*math.sin(t*7.1)+.03
    if name=='man' and b-t<.42: fl=.35 if int((b-t)*14)%2 else 1
    if fl<1: f=cv2.convertScaleAbs(f,alpha=fl)
    f=cv2.multiply(f,vig,scale=1/255); f=cv2.add(f,grain[i%6])
    if name=='dawn' and t-a<.4: f=cv2.addWeighted(f,1,np.full_like(f,255),.5*(1-(t-a)/.4),0)
    for (s0,e0,_,_),(ci,ia) in zip(caps,CI):
        if s0<=t<e0: f[1290:1550]=cv2.add(cv2.multiply(f[1290:1550],ia,scale=1/255),ci); break
    if TT-t<.5: f=cv2.convertScaleAbs(f,alpha=max(0,(TT-t)/.5))
    return f
if sys.argv[1]=='s':
    ts=[1.5,10.5,15.5,21,24,31,36.5,43,47,49.8,51.8,34]
    fs=[cv2.resize(frame(int(t*30)),(432,768),interpolation=cv2.INTER_AREA) for t in ts]
    cv2.imwrite('sheet.png',np.vstack([np.hstack(fs[:4]),np.hstack(fs[4:8]),np.hstack(fs[8:])])[:,:,::-1])
else:
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p tmp.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0; import os; os.rename('tmp.mp4','video.mp4')
