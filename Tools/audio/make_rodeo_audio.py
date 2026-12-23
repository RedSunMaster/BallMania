"""Seeded rodeo effects and two synchronised 38 second western loops."""
from pathlib import Path
import wave
import numpy as np

out=Path(__file__).resolve().parents[2]/'Imports/Audio/Final'
rate=44100
rng=np.random.default_rng(941)


def track(seconds):
    return np.zeros(round(seconds*rate))


def hit(a,start,duration,hz,end=None,gain=1,noise=0,decay=5):
    t=np.arange(round(rate*duration))/rate
    phase=2*np.pi*(hz*t+((end or hz)-hz)*t*t/(2*duration))
    tone=np.sin(phase)+.32*np.sin(2*phase)+.18*np.sin(3*phase)
    if noise:
        texture=np.convolve(rng.standard_normal(len(t)),np.ones(noise)/np.sqrt(noise),'same')
        tone=.25*tone+texture*(.65+.35*np.sin(phase))
    envelope=np.minimum(t*230,1)*np.minimum((duration-t)*80,1)*np.exp(-decay*t/duration)
    a[(round(start*rate)+np.arange(len(t)))%len(a)]+=gain*tone*envelope


def save(name,a):
    with wave.open(str(out/('S_'+name+'.wav')),'wb') as f:
        f.setparams((1,2,rate,0,'NONE','NONE'))
        f.writeframes((a*(27000/np.max(abs(a)))).astype('<i2').tobytes())


def main():
    out.mkdir(exist_ok=True,parents=True)
    for name,d,notes in [
        ('Snort',1,[(0,.86,53,24,1,80,2),(.1,.65,92,51,.45,0,2)]),
        ('Scrape',.5,[(0,.5,85,460,1,13,1)]),
        ('Toss',1,[(0,.3,130,38),(.04,.85,390,1710,.4,0,2)]),
        ('Whip',.45,[(0,.15,280,1680,.45,6,1),(.13,.29,1300,80,1,2,9)]),
        ('Crash',1.3,[(0,1.2,210,45,1,19),(.09,.72,410,80,.65,0,4),(.18,.93,600,80,.5,4)]),
        ('Bell',2.5,[(s,1.35,f,f,g) for s in (0,.46,.92) for f,g in ((625,1),(1195,.65),(1665,.35))]),
        ('Hooves',1,[(s,.23,160,52,g) for s,g in zip((0,.11,.29,.52,.63,.81),(1,.66,.9,1,.7,.85))]),
        ('Crowd',20,[(rng.uniform(0,20),rng.uniform(.5,2),rng.uniform(160,380),250,.2,27,1) for _ in range(240)])]:
        a=track(d)
        for note in notes: hit(a,*note)
        save('Rodeo_'+name,a)
    for intense in (False,True):
        a=track(38)
        beat=38/80
        for i in range(80):
            t=i*beat
            root=(110,110,146.83,110,164.81,146.83,110,164.81,146.83,110)[i//8]
            hit(a,t,.56,root*(1 if i%2==0 else .75),gain=.7)
            for ratio in (2,2.52,3): hit(a,t+beat*.5,.32,root*ratio,gain=.22)
            for j in range(2 if intense else 1):
                f=root*(3,4,4.5,5,6,5,4,3)[(i+j*2)%8]
                hit(a,t+j*beat/2,.38,f*1.015,f,.32)
                hit(a,t+j*beat/2,.18,118,52,.58 if intense else .3)
            hit(a,t+beat*.75,.14,330,270,.15,4)
        save('Music_Rodeo'+('Intense' if intense else ''),a)


if __name__=='__main__':
    main()
