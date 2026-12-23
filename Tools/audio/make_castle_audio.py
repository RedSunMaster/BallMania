"""Build eight original Gate Crashers mono cues at 44.1 kHz."""
from pathlib import Path
import wave
import numpy as np

OUT = Path(__file__).resolve().parents[2] / 'Imports/Audio/Final'
R = 44100
rng = np.random.default_rng(805)


def bed(seconds):
    return np.zeros(round(seconds*R))


def note(buf, start, duration, hz, gain, decay=4, brass=False, bend=0):
    t = np.arange(round(duration*R))/R
    phase = 2*np.pi*(hz*t + bend*t*t/2)
    wavelet = np.sin(phase)+.32*np.sin(phase*2)+.14*np.sin(phase*3)
    if brass:
        wavelet += .23*np.sin(4*phase)+.11*np.sin(5*phase)
    env = np.minimum(1,t*90)*np.minimum(1,(duration-t)*40)*np.exp(-decay*t/duration)
    buf[(round(start*R)+np.arange(len(t)))%len(buf)] += gain*env*wavelet


def noise(buf, width, gain, cycles):
    x = rng.standard_normal(len(buf))
    smooth = np.cumsum(np.r_[0,x[-width+1:],x])
    buf[:] += gain*(smooth[width:]-smooth[:-width])/np.sqrt(width)*(
        .6+.4*np.sin(2*np.pi*cycles*np.arange(len(buf))/len(buf)))


def save(name, buf):
    fade = np.linspace(0,1,220)
    buf[:220] *= fade
    buf[-220:] *= fade[::-1]
    with wave.open(str(OUT/('S_'+name+'.wav')), 'wb') as f:
        f.setparams((1,2,R,0,'NONE',''))
        f.writeframes((buf*24500/max(abs(buf))).astype('<i2').tobytes())


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    a=bed(1)
    for start, f, length in [(0,392,.28),(.31,587,.68)]:
        note(a,start,length,f,1,.8,True)
        note(a,start,length,f/2,.35,1,True)
    save('Castle_Fanfare',a)
    for cue, freqs in [('Through',[784,988,1175]),('Clang',[197,533,891,1421]),('Crash',[93,61,138])]:
        a=bed(.85)
        for i,f in enumerate(freqs):
            note(a,i*(.085 if cue=='Through' else .008),.58,f,1,5,bend=-75 if cue=='Crash' else 0)
        if cue!='Through':
            noise(a,24 if cue=='Crash' else 4,.9,3)
            a *= np.exp(-np.arange(len(a))/R*6)
        save('Castle_'+cue,a)
    a=bed(3)
    noise(a,260,.8,9)
    noise(a,19,.18,17)
    for j in range(12):
        note(a,j/4,.19,145+(j%3)*97,.75)
        note(a,j/4+.04,.15,821,.25)
    save('Castle_Grind',a)
    a=bed(20)
    noise(a,180,.2,7)
    noise(a,12,.045,17)
    for start in [2,8,15,15.6]:
        note(a,start,.19,1500,.32,2,bend=3200)
        note(a,start+.22,.17,2100,.27,3,bend=-4100)
    save('Castle_Ambient',a)
    for intense in (False,True):
        a=bed(38)
        beat=38/64
        for j in range(64):
            root=[146.83,130.81,98,110,146.83,174.61,130.81,110][j//4%8]
            t=j*beat
            note(a,t,.55,root,.6,3)
            note(a,t,.29,97,.52,5,bend=-220)
            for k in range(2 if intense else 1):
                ratio=[2,3,4,3,2.4,3,4,4.5][(j+k+(j//16)*2)%8]
                note(a,t+beat*k/2,.55,root*ratio,.37,3,intense)
            if intense:
                note(a,t+beat*.5,.2,73,.45,4,bend=-210)
        save('Music_Castle'+('Intense' if intense else ''),a)


if __name__=='__main__':
    main()
