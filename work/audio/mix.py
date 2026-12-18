"""Bake short, level-matched one-shots. No DSP or network fetch at play time."""
import json, subprocess
from pathlib import Path
import numpy as np
from scipy import signal
root=Path(__file__).parent
sr=24000
rng=np.random.default_rng(45)
def n(s): return round(sr*s)
def read(name,rate=1):
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(root/'source'/name),'-ac','1','-ar',str(sr),'-f','f32le','-'])
    x=np.frombuffer(raw,'<f4').astype(float)
    return signal.resample_poly(x,100,round(rate*100))
def unit(x):
    return x/max(1e-8,np.abs(x).max())
def band(x,lo,hi):
    return unit(signal.sosfilt(signal.butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),x))
def edge(x,a=.006,b=.05):
    t=np.arange(len(x))/sr
    return x*np.sin(np.minimum(1,t/a)*np.pi/2)**2*np.sin(np.minimum(1,t[::-1]/b)*np.pi/2)**2
def layers(sec,*parts):
    x=np.zeros(n(sec))
    for delay,vol,y in parts:
        d=n(delay)
        x[d:d+len(y)]+=vol*y[:len(x)-d]
    return edge(x,.004,.046)
def grain(sec,lo,hi,attack,decay):
    t=np.arange(n(sec))/sr
    return unit(edge(band(rng.normal(size=len(t)),lo,hi)*np.exp(-t/decay),attack,.032))
def body(hz):
    t=np.arange(n(.16))/sr
    return unit(edge(np.sin(2*np.pi*hz*(t+.012*(1-np.exp(-65*t))))*np.exp(-36*t),.009))
def sw(i,rate=1,hi=2400):
    return edge(band(read(f'swish-{i}.wav',rate),90,hi),.009,.025)
cloth=[band(read(f'step_cloth{i}.ogg',.91),70,1050) for i in [1,2,3,4]]
leather=[band(read(f'step_lth{i}.ogg',.94),80,1550) for i in [1,2,33,4]]
# Contact on concrete. Preserve the double heel/sole transient, no tile squeak.
concrete=[read(f'concrete-{i}.ogg') for i in [0,4,5,2]]
def hard_step(j,lining):
    take=concrete[j]
    sole=band(take,86,3350)
    bite=band(take,960,2950)
    t=np.arange(len(take))/sr
    contact=sole+.16*bite*np.exp(-t/.021)
    # 2 ms ramp keeps the recorded onset intact without a digital click.
    x=np.zeros(n(.132))
    x[:min(len(x),len(contact))]=contact[:len(x)]
    x[n(.009):]+=.31*lining[:len(x)-n(.009)]
    x+=.26*body(119+j*4)[:len(x)]
    return edge(x,.002,.065)
def hard_landing(j):
    # Direct sole contact followed by a quieter roll onto the second foot.
    # No fabric or granular tail. Keep the low body behind the first transient.
    take=concrete[2*j]
    t=np.arange(len(take))/sr
    heel=band(take,72,3600)+.26*band(take,920,3100)*np.exp(-t/.022)
    roll=band(concrete[2*j+1],85,1300)
    x=np.zeros(n(.166))
    for delay,gain,source in [(0,1,heel),(.023+.003*j,.30,roll),(.003,.45,body(93+6*j))]:
        start=n(delay)
        size=min(len(source),len(x)-start)
        x[start:start+size]+=gain*source[:size]
    return edge(np.tanh(1.35*x),.002,.083)
bank={}
def save(name,x,db):
    # Match the loudest 60 ms rather than chasing individual peaks.
    power=np.convolve(x*x,np.ones(n(.06))/n(.06),'valid').max()
    x=x*10**(db/20)/np.sqrt(power)
    assert abs(x).max()<.26
    bank[name]=x
for j in range(4):
    c,l=cloth[j],leather[(j+1)%4]
    # Keep the original random stream for the unchanged non-footstep layers.
    rng.normal(size=n(.15))
    step=hard_step(j,l)
    save('step'+str(j),step,-40+[0,-.8,.4,-.45][j])
    save('wall'+str(j),layers(.168,(0,.52,l),(.009,.35,c),(.006,.26,body(163+j*4))),-40)
for j in range(2):
    rng.normal(size=n(.23))  # Keep later effects sample-identical to V46.
    save('land'+str(j),hard_landing(j),-33.8)
    save('touch'+str(j),layers(.16,(0,.6,cloth[j]),(.006,.38,grain(.108,260,1500,.006,.03))),-39)
    save('jump'+str(j),layers(.215,(0,.42,cloth[3-j]),(.008,.5,sw([1,3][j],.87)),(.027,.14,grain(.16,450,1900,.028,.05))),-37.6)
    save('slash'+str(j),layers(.22,(0,.62,sw([10,12][j],.84)),(.008,.41,sw([1,7][j],.95)),(.016,.13,grain(.19,950,3400,.022,.035))),-35.4)
save('plant',layers(.24,(0,.75,leather[3]),(.011,.62,body(107)),(.004,.25,grain(.126,360,1720,.008,.038))),-34.4)
save('brake',layers(.196,(0,.47,leather[2]),(.006,.44,grain(.176,200,1180,.02,.055))),-38)
save('slide',layers(.41,(0,.5,cloth[1]),(.013,.6,grain(.38,190,1040,.043,.15)),(.066,.14,grain(.34,650,2100,.04,.14))),-38.4)
save('wind',layers(.298,(0,.75,sw(9,.74)),(.019,.37,sw(10,.67)),(.009,.32,grain(.27,310,1960,.037,.086))),-33.9)
t=np.arange(n(.68))/sr
chime=sum(a*np.sin(2*np.pi*f*(t+.007*np.exp(-30*t))) for f,a in [(294,.32),(440,.46),(882,.18),(1321,.06)])
save('fury',layers(.68,(0,.8,sw(7,.6)),(.042,.56,grain(.42,160,1300,.059,.12)),(.038,.54,edge(chime*np.exp(-5*t),.078,.15))),-35.2)
pcm=bytearray()
index={}
for key,x in bank.items():
    index[key]=[len(pcm)//2,len(x)]
    pcm.extend(np.round(32767*x).astype('<i2').tobytes())
(root/'bank.pcm').write_bytes(pcm)
(root/'bank.json').write_text(json.dumps(index,indent=2)+'\n')
