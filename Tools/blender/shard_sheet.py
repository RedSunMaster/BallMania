"""Flat shaded orthographic rasterizer for the board shard mesh triangles."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor, ImageFilter
from math import sin, cos

INK="#2a193f"


def render(tris, palette, angle, tilt, scale=3400):
    a,b=cos(angle),sin(angle)
    c,d=cos(tilt),sin(tilt)
    view=np.array([[a,-b,0],[-b*c,-a*c,-d],[-b*d,-a*d,c]])
    im=np.zeros((1100,1100,4),np.uint8)
    depth=np.full(im.shape[:2],-np.inf)
    for verts,slot in tris:
        p,q,r=np.array(verts)@view.T*scale+[550,550,0]
        u,v=q-p,r-p
        normal=np.cross(u,v)
        if normal[2]>=-1e-7:
            continue
        x,y=np.floor(np.minimum.reduce([p,q,r])[:2]).astype(int)
        X,Y=np.ceil(np.maximum.reduce([p,q,r])[:2]).astype(int)
        j,i=np.mgrid[y:Y,x:X]
        s=((i-p[0])*v[1]-(j-p[1])*v[0])/normal[2]
        t=((j-p[1])*u[0]-(i-p[0])*u[1])/normal[2]
        z=p[2]+u[2]*s+v[2]*t
        sub=depth[y:Y,x:X]
        mask=(s>=-1e-7)&(t>=-1e-7)&(s+t<=1.0000001)&(z>sub)
        sub[mask]=z[mask]
        light=-normal@[-.5,-.65,.58]/np.linalg.norm(normal)
        rgb=np.array(ImageColor.getrgb("#"+palette[slot]))
        if slot=="Dough" and abs(normal[2]/np.linalg.norm(normal)+c)>.01:
            rgb=np.array([255,157,48])
        im[y:Y,x:X][mask]=[*np.minimum(255,rgb*(1.07 if light>.75 else .94 if light>.28 else .76)),255]
    pic=Image.fromarray(im)
    return pic.crop(pic.getbbox())


def draw(meshes,palette,out):
    sheet=Image.new("RGB",(960,480),"#241935")
    pen=ImageDraw.Draw(sheet)
    def label(x,y,text,size=17,color="white"):
        pen.text((x,y),text,font=ImageFont.truetype("arialbd.ttf",size),fill=color,anchor="mm")
    def paste(pic,target,x,y,w):
        small=pic.resize((w,round(pic.height*w/pic.width)),Image.Resampling.LANCZOS)
        target.paste(small,(x-w//2,y-small.height//2),small)
    for i,mesh in enumerate(meshes):
        x=120+i*240
        pic=render(mesh,palette,[-.23,.1,-.15,.2][i],.64)
        label(x,28,["A","B","C","CRUMB"][i]+"    /    "+str(len(mesh))+" tris")
        paste(pic,sheet,x,151,205 if i<3 else 85)
        for j,w in enumerate([20,30,40]):
            paste(pic,sheet,x-60+j*60,293,w if i<3 else int(w*.4))
    hero=render(meshes[0],palette,.49,.55)
    icon=Image.new("RGBA",(1024,1024))
    paste(hero,icon,505,476,885)
    pen2=ImageDraw.Draw(icon)
    pen2.polygon([(705,846),(779,805),(850,856),(817,926),(745,923)],"#ffad38")
    alpha=icon.getchannel("A").point(lambda n:255 if n>128 else 0)
    rim=Image.new("RGBA",icon.size,INK)
    rim.putalpha(alpha.resize((256,256)).filter(ImageFilter.MaxFilter(19)).resize(icon.size))
    rim.alpha_composite(icon)
    for n in [256,512]:
        rim.resize((n,n),Image.Resampling.LANCZOS).save(out/f"T_CookieShard_{n}.png")
    pen.rectangle((0,340,960,480),"#796393")
    for i,w in enumerate([24,48,24,48]):
        x=120+240*i
        pen.rounded_rectangle((x-88,370,x+88,450),40,"white" if i<2 else INK)
        paste(rim,sheet,x-24,410,w)
        label(x+22,410,"15",round(w*.75),INK if i<2 else "white")
    sheet.save(out/"Preview.png")
