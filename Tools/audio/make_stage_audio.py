"""Offline music-hall loops, cues and UI sprites for Hey Presto."""
from pathlib import Path
import wave
import numpy as np
from PIL import Image, ImageDraw

root=Path(__file__).resolve().parents[2]/'Imports'
rate=44100
rng=np.random.default_rng(10)

def cue(name,seconds,events,peak=25000):
    signal=np.zeros(round(seconds*rate))
    for start,length,f,end,level in events:
        t=np.arange(round(length*rate))/rate
        phase=2*np.pi*t*(f+(end-f)*t/(2*length))
        sound=(np.sin(phase)+.23*np.sin(2*phase)+.12*np.sin(3*phase)
               if f else np.diff(rng.normal(size=len(t)+1)))
        env=np.minimum(1,t/.005)*(1-t/length)**2
        np.add.at(signal,(round(start*rate)+np.arange(len(t)))%len(signal),level*sound*env)
    with wave.open(str(root/'Audio'/'Final'/('S_'+name+'.wav')),'wb') as out:
        out.setparams((1,2,rate,0,'NONE',''))
        out.writeframes((signal*peak/max(abs(signal))).astype('<i2').tobytes())

def build():
    cue('Stage_Hum',2,[(i/4,1,f,f,.6) for i in range(8) for f in (132,198,265)],peak=9500)      # a bed under the music, not over it
    cue('Stage_Drum',1,[(i/24,.095,180,68,1 if i%8==7 else .25) for i in range(24)]
        +[(i/24,.08,0,0,.07) for i in range(24)])
    cue('Stage_Presto',1.3,[(0,.29,0,0,.2)]+[(i*.055,.95,f,f,1) for i,f in enumerate([523,659,784,1047,1568])])
    cue('Stage_Trombone',1.2,[(0,.42,330,261,1),(.4,.8,262,110,1)],peak=15000)
    cue('Stage_Applause',1.4,[(rng.uniform(0,1.2),rng.uniform(.03,.12),0,0,.5) for _ in range(125)])
    for intense in (False,True):
        ev=[]
        beat=38/(96 if intense else 64)
        for i in range(round(38/beat)):
            key=[0,5,0,7,9,2,7,0][i//4%8]
            for note in ([0 if i%4==0 else 7] if i%2==0 else [12,15 if key in (9,2) else 16,19]):
                hz=130.8128*2**((key+note)/12)
                ev.append((beat*i,beat*.8,hz,hz,.55))
            n=[12,16,19,21,19,16,14,12][i%8]
            hz=261.6256*2**((key+n)/12)
            ev.extend([(beat*(i+.62),beat*.58,hz,hz,.4),(beat*i,.1,0,0,.035)])
        cue('Music_Stage'+('Intense' if intense else ''),38,ev)
    for glyph in (False,True):
        im=Image.new('RGBA',(1024,1024))
        d=ImageDraw.Draw(im)
        gold='white' if glyph else '#ffcd42'
        if not glyph:
            for a,c in [(0,'#ef426d'),(180,'#4edafa')]:
                d.arc((110,110,914,914),a,a+115,gold,46)
                x,y=(175,360) if a else (849,664)
                d.ellipse((x-119,y-119,x+119,y+119),c,'white',23)
                d.ellipse((x-65,y-65,x-14,y-14),'white')
        d.line((165,863,668,360),'white',125)
        if not glyph:
            d.line((240,788,590,438),'#271738',86)
        d.polygon([(745+np.sin(i*np.pi/5)*r,277-np.cos(i*np.pi/5)*r)
                   for i in range(10) for r in [232 if i%2==0 else 111]],gold)
        im.resize((256,256),Image.Resampling.LANCZOS).save(root/'UI'/('T_UI_WandGlyph.png' if glyph else 'T_UI_HeyPresto.png'))

if __name__=='__main__':
    build()
