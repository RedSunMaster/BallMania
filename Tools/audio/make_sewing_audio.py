"""Deterministic wool percussion, music box and pizzicato loops. Run with Python and numpy."""
from pathlib import Path
import wave
import numpy as np

OUT=Path(__file__).resolve().parents[2]/'Imports/Audio/Final'
RATE=44100
TAU=2*np.pi

def clock(seconds):
    return np.arange(round(RATE*seconds))/RATE

def write(name,x):
    data=np.round(x*(26800/np.max(np.abs(x)))).astype('<i2')
    assert abs(int(data[0])-int(data[-1]))<200
    with wave.open(str(OUT/('S_'+name+'.wav')),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','NONE'))
        f.writeframes(data.tobytes())

def note(f,d=.4,drop=0,metal=0):
    t=clock(d)
    phase=TAU*(f*t+drop*.04*(1-np.exp(-25*t)))
    env=(1-np.exp(-900*t))*np.exp(-6*t/d)*np.minimum(1,(d-t)*120)
    return env*(np.sin(phase)+.32*np.sin(phase*2)+metal*np.sin(phase*2.72))

def place(x,t,y):
    i=round(t*RATE)
    np.add.at(x,(np.arange(len(y))+i)%len(x),y)

def music(intense):
    x=clock(38)*0
    beat=38/64
    for b,root in enumerate([48,53,55,52,53,50,55,48]*2):
        for j in range(8):
            when=(4*b+j/2)*beat
            def tone(offset,d=.36):
                return note(440*2**((root+offset-69)/12),d,metal=.18)
            if j%4==0:
                place(x,when,.66*tone(-12 if not j else -5,.65))
                place(x,when,.53*note(61,.23,98))
            if j in (0,3,4,6,7) or intense:
                major=3 if root in (50,52) else 4
                seq=[12,19,12+major,19,24,19,12+major,7]
                place(x,when,.33*tone(seq[(j+2*(b%2))%8],.49))
            if j in (2,6): place(x,when,.32*note(427,.09,530,.36))
            if intense:
                place(x,when+beat/4,.14*tone(24 if j%2 else 19,.16))
                place(x,when,.3*tone(0,.22))
    write('Music_Sewing'+('Intense' if intense else ''),x)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    t=clock(2)
    rng=np.random.default_rng(12)
    rumble=sum(rng.normal()*np.sin(TAU*f*t) for f in range(48,171,2))
    write('Sewing_Rumble',rumble*(.66+.19*np.cos(TAU*3*t)+.12*np.cos(TAU*7*t))*np.sin(np.pi*np.minimum(1,np.minimum(t,2-t)*40)/2))
    for name,events in {
        'Thump':[(0,65,.46,158,0),(.009,123,.15,178,.1)],
        'Squash':[(0,176,.3,720,.1),(.155,920,.08,330,.45),(.167,530,.09,90,.35)],
        'Pop':[(0,595,.24,-410,.06),(.047,890,.17,-212,.15)],
        'Glow':[(0,659,.34,0,.12),(.075,988,.42,0,.21),(.16,1318,.43,0,.21)],
        'Bell':[(0,1318,1.3,0,.8),(.018,1322,1.24,0,.39),(.22,1760,1.2,0,.63)]
    }.items():
        x=clock(max(a+d for a,f,d,*_ in events)+.02)*0
        for a,*params in events: place(x,a,note(*params))
        write('Sewing_'+name,x)
    music(False)
    music(True)

if __name__=='__main__': main()
