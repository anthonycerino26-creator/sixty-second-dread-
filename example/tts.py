import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import butter,sosfilt
k=Kokoro('tts/kokoro-v1.0.onnx','tts/voices-v1.0.bin'); SR=24000
# scene, voice(N narrator/R radio), text, gap after
L=[('radio','N',"My grandfather left me a radio that only gets one station.",.25),
('radio','N',"Every night at three, a man reads the weather for our street.",.15),
('street','N',"Just our street.",.25),
('street','R',"Light rain, at number nine.",.3),
('street','N',"He was always right.",.35),
('lit','R',"Number twelve. Kitchen light on, until three fifteen.",.3),
('lit','N',"I looked across the road. It was on.",.3),
('dark','N',"At three fifteen, it went off.",.45),
('dawn','N',"By morning, number twelve was empty.",.15),
('dawn','N',"The neighbors swore nobody had ever lived there.",.4),
('radio2','N',"Last night, he read my address.",.25),
('radio2','R',"Number fourteen. One occupant. Awake.",.3),
('off','N',"I switched the radio off.",.7),
('off','R',"Radio off. Lamp on.",.25),
('off','R',"Fourteen goes dark at three fifteen.",.4),
('clock','N',"It's three fourteen now. Every light in my house is on.",.35),
('man','N',"And across the road, in the window of number twelve,",.15),
('man','N',"a man is reading from a sheet of paper.",.7),
('black','R',"Goodnight, fourteen.",1.0)]
def trim(a):
    i=np.where(np.abs(a)>.012)[0]; return a[max(0,i[0]-400):i[-1]+1500]
bp=butter(4,[380,2900],'band',fs=SR,output='sos')
t=.35;cues=[];tr=[]
for sc,v,x,g in L:
    a,_=k.create(x,voice='am_michael' if v=='N' else 'bm_george',speed=1.0 if v=='N' else .9,lang='en-us' if v=='N' else 'en-gb')
    a=trim(np.asarray(a,float).ravel())
    if v=='R': a=np.tanh(sosfilt(bp,a)*5)
    a*= (.1 if v=='N' else .085)/np.sqrt((a**2).mean())
    cues.append(dict(sc=sc,v=v,x=x,s=t,e=t+len(a)/SR)); tr.append((t,a)); t+=len(a)/SR+g
T=t+.2
n=int(T*SR); out=np.zeros(n)
for s,a in tr: i=int(s*SR); out[i:i+len(a)]+=a[:n-i]
sf.write('voice.wav',out,SR); json.dump(dict(T=T,cues=cues),open('cues.json','w'))
print('T',round(T,2))
for c in cues: print(f"{c['s']:.2f}-{c['e']:.2f} {c['sc']} {c['x']}")
