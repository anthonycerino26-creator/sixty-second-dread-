import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
D=json.load(open('cues.json'));cu=D['cues'];T=D['T'];SR=48000;n=int(T*SR);t=np.arange(n)/SR;rng=np.random.default_rng(1)
v,_=sf.read('voice.wav');v=resample_poly(v,2,1);v=np.pad(v,(0,max(0,n-len(v))))[:n]
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def seg(names,f=.08):
    g=np.zeros(n)
    for q,nx in zip(cu,cu[1:]+[None]):
        if q['sc'] in names: g[int((q['s']-.12)*SR):int((nx['s']-.12 if nx else T)*SR)]=1
    k=int(f*SR);return np.convolve(np.pad(g,k,'edge'),np.ones(k)/k,'same')[k:-k]
w=rng.standard_normal(n)
drone=sum(np.sin(2*np.pi*f*t+p)*(.6+.4*np.sin(2*np.pi*r*t+p)) for f,p,r in((55,0,.07),(55.6,1,.05),(82.6,2,.09),(110.4,.5,.11),(116.7,3,.04)))
drone*=.013*(.55+.9*t/T)
high=(np.sin(2*np.pi*1244*t)+np.sin(2*np.pi*1319*t))*.0022*np.clip((t-41)/8,0,1)
rain=bp(rng.standard_normal(n),700,7000)*.012*seg(['street','lit','dark','man'],.3)
rg=np.zeros(n)
for q in cu:
    if q['v']=='R': rg[int((q['s']-.15)*SR):int((q['e']+.12)*SR)]=1
rg=np.convolve(rg,np.ones(1500)/1500,'same')
stat=bp(w,900,3500)*.013*(rg+.35*seg(['radio','radio2']))
m=v+drone+high+rain+stat
def add(at,x): i=int(at*SR);x=x[:n-i];m[i:i+len(x)]+=x
def click(a): k=np.arange(2400)/SR; return a*(rng.standard_normal(2400)*np.exp(-k*900)+np.sin(2*np.pi*170*k)*np.exp(-k*90))
def boom(a): k=np.arange(int(1.8*SR))/SR; return a*np.sin(2*np.pi*(38*k+9*(1-np.exp(-k*9))))*np.exp(-k*2.6)
S=lambda sc:next(q['s'] for q in cu if q['sc']==sc)-.12
off=next(q for q in cu if q['x'].startswith('I switched'))['e']-.25
add(off,click(.22));add(S('dark')+0,click(.16));add(S('radio2'),boom(.13));add(S('man'),boom(.2));add(S('black'),click(.25));add(S('black'),boom(.24))
m*=np.clip((T-t)/.5,0,1)
sf.write('mix.wav',np.stack([m,m],1),SR)
