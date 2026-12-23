"""Deterministic mono PCM. Periodic pads and wrapped notes for seamless loops."""
from pathlib import Path
import wave
import numpy as np

ROOT=Path(__file__).resolve().parents[2]/'Imports'
SR=44100
rng=np.random.default_rng(2112)
tau=2*np.pi

def clock(seconds):
    return np.arange(round(seconds*SR))/SR

def save(name,x,peak=.7):
    with wave.open(str(ROOT/'Audio/Final'/('S_'+name+'.wav')),'wb') as out:
        out.setparams((1,2,SR,0,'NONE','NONE'))
        out.writeframes((x*(32766*peak/max(abs(x)))).astype('<i2').tobytes())

def air(t,mid,width):
    f=np.fft.rfftfreq(len(t),1/SR)
    return np.fft.irfft(np.exp(-((f-mid)/width)**2+1j*tau*rng.random(len(f))),n=len(t))*np.sqrt(len(t))

def note(t,f,decay):
    return np.sin(tau*f*t)*(1-np.exp(-900*t))*np.exp(-decay*t)

def music(hard):
    t=clock(38)
    x=np.zeros_like(t)
    for i,root in enumerate((50,45,47,43,50,54,43,45)*2):
        for j,step in enumerate((12,19,24,26,28,26,19,16)):
            f=440*2**((root+step-69)/12)
            a=clock(2)
            ids=(np.arange(len(a))+round((8*i+j)*38/128*SR))%len(t)
            y=note(a,f,4)+.3*note(a,f*2.01,7)
            if j==0: y+=2*note(a,f/4,1.9)
            if hard and j%2==0: y+=1.7*note(a,65,13)+.3*air(a,4500,1200)*np.exp(-38*a)
            x[ids]+=y*np.minimum(1,(2-a)*20)
    save('Music_Fjord'+('Intense' if hard else ''),x,.52)

def icons():
    from PIL import Image,ImageDraw,ImageFont
    for glyph in (False,True):
        im=Image.new('RGBA',(1024,1024))
        p=ImageDraw.Draw(im)
        if glyph:
            p.polygon([(60,418),(570,418),(570,166),(986,512),(570,858),(570,606),(60,606)],'white')
        else:
            ink='#241c41'
            p.rounded_rectangle((32,95,990,923),180,'#143656',ink,38)
            p.polygon([(52,363),(787,189),(966,683),(225,887)],'#73dfff')
            p.polygon([(52,363),(787,189),(827,301),(86,491)],'#ffcf39')
            p.text((623,541),'5',font=ImageFont.truetype(str(ROOT/'UI/LilitaOne-Regular.ttf'),430),anchor='mm',fill='white',stroke_width=19,stroke_fill=ink)
            for y in (544,615,681): p.line((65,y,347,y-65),'white',24)
            p.ellipse((200,363,557,720),'#ff4384',ink,26)
            p.ellipse((271,418,373,511),'#ffeafa')
        im.resize((256,256),Image.Resampling.LANCZOS).save(ROOT/'UI'/('T_UI_WindGlyph.png' if glyph else 'T_UI_PolarShuffle.png'))

if __name__=='__main__':
    icons()
    t=clock(2)
    save('Ice_Slide',air(t,3900,2000)*(.8+.2*np.cos(tau*4*t)),.4)
    t=clock(10)
    save('Ice_Wind',(air(t,310,190)+.6*air(t,780,75))*(.65+.23*np.cos(tau*.3*t)+.12*np.sin(tau*.7*t)))
    t=clock(.7)
    save('Ice_Ring',note(t,1175,9)+.4*note(t,1760,11))
    save('Ice_Thock',note(t,240,28)+.5*note(t,619,40)+air(t,1900,1200)*np.exp(-110*t))
    for big in (False,True):
        t=clock(3)
        x=air(t,89,70)*np.sin(np.pi*t/3)**2
        for start in rng.uniform(0,2.4,32 if big else 13):
            a=clock(.55)
            i=int(start*SR)
            x[i:i+len(a)]+=note(a,rng.uniform(150,540),14)+air(a,2700,2100)*np.exp(-65*a)
        save('Ice_Break' if big else 'Ice_Crack',x)
    music(False)
    music(True)
