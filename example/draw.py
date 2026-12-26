import cairocffi as C, numpy as np, cv2, math, random, sys, json, subprocess
W,H=1080,1920; Z=1.2; CW,CH=int(W*Z),int(H*Z)
AMB=(1,.72,.32)
def surf():
    s=C.ImageSurface(C.FORMAT_ARGB32,CW,CH); c=C.Context(s); c.scale(Z,Z); return s,c
def arr(s): return np.frombuffer(s.get_data(),np.uint8).reshape(CH,CW,4)[:,:,2::-1].copy()
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def R(c,x,y,w,h,col,a=1,r=0):
    c.new_path()
    if r:
        for cx,cy,q in((x+w-r,y+r,-.5),(x+w-r,y+h-r,0),(x+r,y+h-r,.5),(x+r,y+r,1)): c.arc(cx,cy,r,q*math.pi,(q+.5)*math.pi)
        c.close_path()
    else: c.rectangle(x,y,w,h)
    c.set_source_rgba(*col,a); c.fill()
def P(c,pts,col,a=1):
    c.new_path(); [c.line_to(*p) for p in pts]; c.close_path(); c.set_source_rgba(*col,a); c.fill()
def V(c,x,y,w,h,stops):
    g=C.LinearGradient(0,y,0,y+h)
    for o,col in stops: g.add_color_stop_rgba(o,*col[:3],col[3] if len(col)>3 else 1)
    c.new_path(); c.rectangle(x,y,w,h); c.set_source(g); c.fill()
def G(c,x,y,r,col,a,sy=1):
    c.save(); c.translate(x,y); c.scale(1,sy); g=C.RadialGradient(0,0,0,0,0,r)
    for o,k in((0,1),(.25,.55),(.55,.18),(1,0)): g.add_color_stop_rgba(o,*col,a*k)
    c.set_source(g); c.rectangle(-r,-r,2*r,2*r); c.fill(); c.restore()
def T(c,t,x,y,size,col,a=1,font='Inter',bold=True):
    c.select_font_face(font,C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if bold else C.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e=c.text_extents(t); c.move_to(x-e[2]/2-e[0],y); c.set_source_rgba(*col,a); c.show_text(t)
def window(c,x,y,w,h,lit,cur=True,frame=rgb('1b2730')):
    R(c,x-14,y-14,w+28,h+28,frame)
    if lit=='amb': V(c,x,y,w,h,[(0,rgb('ffd382')),(1,rgb('e08a35'))])
    elif lit=='dim': V(c,x,y,w,h,[(0,rgb('8f6330')),(1,rgb('d9964a'))])
    elif lit=='dawn': V(c,x,y,w,h,[(0,rgb('3a4850')),(1,rgb('242e35'))])
    else: V(c,x,y,w,h,[(0,rgb('0c151c')),(1,rgb('070c11'))])
    if cur:
        cc=rgb('b56a2a') if lit in('amb','dim') else rgb('1a252d')
        for sx in(0,1):
            x0=x if sx==0 else x+w; d=1 if sx==0 else -1
            P(c,[(x0,y),(x0+d*w*.3,y),(x0+d*w*.2,y+h*.55),(x0+d*w*.12,y+h),(x0,y+h)],cc,.85)
def panes(c,x,y,w,h,frame=rgb('1b2730')):
    R(c,x+w/2-6,y,12,h,frame); R(c,x,y+h*.45-6,w,12,frame); R(c,x-26,y+h+12,w+52,20,frame)
def radio(on):
    s,c=surf(); V(c,0,0,W,H,[(0,rgb('0b1318')),(.55,rgb('16222a')),(1,rgb('0a0f13'))])
    for i in range(0,W,90): R(c,i,0,3,1300,(0,0,0),.25)
    if on: G(c,540,800,900,AMB,.34)
    V(c,0,1190,W,730,[(0,rgb('3a2418')),(.12,rgb('24160f')),(1,rgb('0b0705'))])
    for i in range(14): R(c,0,1215+i*i*4,W,2+i*.3,(0,0,0),.25)
    if on: G(c,540,1230,620,AMB,.35,.25)
    G(c,540,1205,560,(0,0,0),.9,.09)
    R(c,170,1175,70,30,rgb('0e0906'));R(c,840,1175,70,30,rgb('0e0906'))
    R(c,120,560,840,625,rgb('2a170e'),1,70); R(c,134,570,812,600,rgb('5a321c'),1,60)
    c.save(); c.rectangle(134,600,812,560); c.clip()
    random.seed(4)
    for i in range(46):
        y=590+i*13; c.move_to(134,y); c.curve_to(380,y+random.uniform(-16,16),700,y+random.uniform(-16,16),946,y+random.uniform(-6,6)); c.set_source_rgba(.13,.06,.03,random.uniform(.15,.5)); c.set_line_width(random.uniform(1,4)); c.stroke()
    c.restore()
    R(c,185,625,710,215,rgb('140c08'),1,26)
    if on: V(c,200,640,680,185,[(0,rgb('ffcf7a')),(1,rgb('d9822c'))])
    else: V(c,200,640,680,185,[(0,rgb('2b2620')),(1,rgb('191612'))])
    ink=rgb('40210b') if on else rgb('57493a')
    R(c,230,745,620,4,ink)
    for i in range(32): R(c,232+i*19.9,745-(34 if i%5==0 else 18),3,(34 if i%5==0 else 18),ink)
    for i,t in enumerate(['54','60','70','90','110','140','160']): T(c,t,236+i*99.5,695,30,ink)
    T(c,'KILOCYCLES',540,800,26,ink)
    R(c,185,875,460,255,rgb('1a100a'),1,20)
    for i in range(15): R(c,200,888+i*16,430,8,rgb('6d5334'),.9,4)
    for x in(735,855):
        G(c,x,1000,75,(0,0,0),.8); c.arc(x,990,50,0,7); c.set_source_rgb(*rgb('1d120b')); c.fill(); c.arc(x-3,986,40,0,7); c.set_source_rgb(*rgb('39251a')); c.fill(); R(c,x-4,950,7,28,rgb('d8b98a'),.8)
    if on: G(c,540,735,640,AMB,.28)
    else: R(c,0,0,W,H,(0.01,.03,.05),.5)
    return arr(s)
def street(dawn=False):
    s,c=surf(); V(c,0,0,W,1150,[(0,rgb('060d14')),(.6,rgb('142633')),(1,rgb('2b4450'))])
    G(c,540,1080,900,rgb('5b8796'),.35,.4)
    random.seed(9)
    for i in range(9): G(c,random.randint(0,W),random.randint(100,600),random.randint(200,420),rgb('0a141c'),.7,.35)
    V(c,0,1140,W,780,[(0,rgb('101b22')),(.2,rgb('0c151b')),(1,rgb('04080b'))])
    # six houses; number 9 in the middle
    for i,(x,w,h,col) in enumerate([(-90,250,330,'0b141a'),(175,215,300,'0d171e'),(410,260,360,'16242d'),(690,215,290,'0d171e'),(925,250,340,'0b141a')]):
        k=rgb(col); y=1150-h; R(c,x,y,w,h,k); P(c,[(x-24,y+4),(x+w/2,y-130),(x+w+24,y+4)],tuple(v*.62 for v in k)); R(c,x+w*.72,y-120,30,90,tuple(v*.62 for v in k))
        for wx in(.16,.58):
            for wy in(.14,): R(c,x+w*wx,y+h*wy,w*.25,74,rgb('050a0e'))
        lit=i in(1,2,4); R(c,x+w*.14,y+h*.54,w*.3,80,rgb('f0a94e') if lit else rgb('050a0e'))
        if lit: R(c,x+w*.29-2,y+h*.54,4,80,k); G(c,x+w*.29,y+h*.54+40,170,AMB,.38)
        R(c,x+w*.62,y+h*.54,w*.22,h*.46,rgb('060b0f'))
    T(c,'9',410+260*.73,1000,34,rgb('d8c9a0'))
    # lamp
    R(c,868,660,10,500,rgb('05090c')); R(c,800,656,78,9,rgb('05090c')); R(c,780,660,52,16,rgb('ffe2a8'),1,6)
    G(c,806,675,330,AMB,.5); P(c,[(790,676),(822,676),(960,1170),(640,1170)],AMB,.07)
    R(c,0,1150,W,14,rgb('22333c'))
    for x,w,a in((230,70,.3),(465,80,.36),(806,90,.4),(980,70,.3)): G(c,x,1330,w*2.2,AMB,a,1.4)
    for i in range(5): P(c,[(540-6-i*7,1300+i*120),(540+6+i*7,1300+i*120),(540+10+i*9,1360+i*125),(540-10-i*9,1360+i*125)],rgb('6f7d80'),.22)
    return arr(s)
def house(mode):
    dawn=mode=='dawn'; s,c=surf()
    if dawn: V(c,0,0,W,H,[(0,rgb('9fb0b4')),(1,rgb('6d7d82'))])
    else: V(c,0,0,W,H,[(0,rgb('07101a')),(1,rgb('1b303c'))])
    wall=rgb('72807f') if dawn else rgb('1d2f39'); dk=rgb('3e4a4d') if dawn else rgb('0b151b')
    R(c,110,560,860,860,wall)
    for y in range(560,1420,26): R(c,110,y,860,4,(0,0,0),.2)
    P(c,[(50,570),(540,190),(1030,570)],dk); P(c,[(150,562),(540,262),(930,562)],wall)
    for y in range(290,560,26):
        d=(y-262)/300*390; R(c,540-d,y,2*d,4,(0,0,0),.2)
    fr=rgb('c3cbc8') if dawn else rgb('0d1820')
    lit='amb' if mode=='lit' else 'dawn' if dawn else None
    for x in(220,680): window(c,x,650,180,230,'dawn' if dawn else None,not dawn,fr); panes(c,x,650,180,230,fr)
    window(c,210,1000,330,270,lit,not dawn,fr); panes(c,210,1000,330,270,fr)
    R(c,660,970,230,450,fr); R(c,680,990,190,430,rgb('2f3b3e') if dawn else rgb('0a1217'))
    for y in(1020,1220): R(c,705,y,140,150,(0,0,0),.25)
    T(c,'12',775,1200,58,rgb('d9c48e') if not dawn else rgb('e9e2c8')); c.new_path(); c.arc(850,1215,8,0,7); c.fill()
    V(c,0,1410,W,510,[(0,rgb('56635f') if dawn else rgb('0e1a1f')),(1,rgb('2c3533') if dawn else rgb('04080a'))])
    P(c,[(670,1420),(880,1420),(1010,1920),(560,1920)],rgb('8d9896') if dawn else rgb('17252c'))
    if mode=='lit':
        G(c,375,1135,620,AMB,.5); P(c,[(210,1420),(540,1420),(700,1920),(60,1920)],AMB,.12)
    if dawn:
        for y,a in((1420,.6),(1250,.35),(1650,.4)): G(c,540,y,1100,rgb('c9d6d8'),a,.25)
        R(c,90,1330,12,240,rgb('3b4648'))
    return arr(s)
def clock():
    s,c=surf(); V(c,0,0,W,H,[(0,rgb('3a2413')),(.6,rgb('6d4320')),(1,rgb('2a180c'))])
    G(c,820,560,900,(1,.8,.45),.75)
    P(c,[(690,360),(950,360),(1030,680),(610,680)],rgb('ffe0a0')); P(c,[(690,360),(720,360),(660,680),(610,680)],rgb('d99a4a'),.5)
    R(c,808,680,24,430,rgb('2b1a0e')); R(c,720,1095,200,30,rgb('2b1a0e'),1,12)
    V(c,0,1120,W,800,[(0,rgb('5b3519')),(.1,rgb('39200f')),(1,rgb('100804'))])
    G(c,360,1125,420,(0,0,0),.8,.1)
    R(c,90,800,560,325,rgb('120d0b'),1,34); R(c,120,832,500,250,rgb('1c0806'),1,16)
    seg={'3':'abgcd','1':'bc','4':'fgbc'}
    def dig(ch,x,y,w=92,h=170,t=17):
        q={'a':(x+t,y,w-2*t,t),'g':(x+t,y+h/2-t/2,w-2*t,t),'d':(x+t,y+h-t,w-2*t,t),'f':(x,y+t,t,h/2-t*1.4),'b':(x+w-t,y+t,t,h/2-t*1.4),'e':(x,y+h/2+t*.4,t,h/2-t*1.4),'c':(x+w-t,y+h/2+t*.4,t,h/2-t*1.4)}
        for k,v in q.items(): R(c,*v,rgb('ff4a2e') if k in seg[ch] else rgb('3a100b'),1,6)
    dig('3',165,872); dig('1',335,872); dig('4',470,872)
    for y in(920,985): R(c,288,y,18,18,rgb('ff4a2e'),1,5)
    G(c,370,957,360,(1,.2,.1),.4)
    return arr(s)
def man():
    s,c=surf(); R(c,0,0,W,H,rgb('16252e'))
    for y in range(0,H,58): R(c,0,y,W,8,(0,0,0),.25)
    x,y,w,h=170,380,740,900; fr=rgb('0a141a')
    window(c,x,y,w,h,'dim',False,fr); c.save(); c.rectangle(x,y,w,h); c.clip()
    G(c,540,1000,560,(1,.85,.5),.5)
    k=rgb('0d0a08')
    P(c,[(300,1300),(318,960),(360,880),(480,835),(600,835),(720,880),(762,960),(780,1300)],k)
    R(c,492,730,96,130,k,1,30); c.save(); c.translate(540,670); c.scale(.8,1); c.arc(0,0,112,0,7); c.set_source_rgb(*k); c.fill(); c.restore()
    P(c,[(425,612),(655,612),(640,590),(618,585),(606,515),(474,515),(462,585),(440,590)],k)
    P(c,[(430,985),(650,985),(664,1215),(416,1215)],rgb('f3e3bd'))
    for i in range(8): R(c,452,1015+i*23,[170,150,176,120,168,140,172,90][i],6,rgb('6a553a'),.75)
    for hx in(414,636): R(c,hx,1090,34,74,k,1,16)
    P(c,[(318,960),(300,1200),(430,1165),(425,1110),(380,1090)],k);P(c,[(762,960),(780,1200),(650,1165),(655,1110),(700,1090)],k)
    for sx,d in((x,1),(x+w,-1)): P(c,[(sx,y),(sx+d*170,y),(sx+d*110,y+500),(sx+d*70,y+h),(sx,y+h)],rgb('5a3417'),.95)
    c.restore(); R(c,x+w/2-7,y,14,130,fr); R(c,x,y+130,w,14,fr); R(c,x-50,y+h+14,w+100,40,fr)
    G(c,540,850,1000,AMB,.2)
    return arr(s)
