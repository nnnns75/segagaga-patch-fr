import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CB='/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
CBI='/usr/share/fonts/truetype/crosextra/Carlito-BoldItalic.ttf'
ADV='/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreadventor-regular.otf'
W,H=480,336
S=4  # suréchantillonnage

def F(p,t): return ImageFont.truetype(p,t*S)

def texte(d,xy,t,f,fill=(255,255,255),contour=(0,0,0),ep=1,ancre='mm'):
    d.text((xy[0]*S,xy[1]*S),t,font=f,fill=fill,anchor=ancre,stroke_width=ep*S,stroke_fill=contour)

def badge_aujourdhui(img):
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((26*S,10*S,214*S,43*S),radius=14*S,fill=(205,190,170,245),outline=(40,30,25,255),width=2*S)
    d.rectangle((26*S,45*S,214*S,48*S),fill=(200,70,30,255))
    d.rectangle((26*S,48*S,214*S,49*S),fill=(30,20,20,255))
    d.rounded_rectangle((40*S,52*S,200*S,74*S),radius=11*S,fill=(15,15,15,250),outline=(90,90,90,255),width=1*S)
    texte(d,(82,27),"AUJOURD'HUI",F(CB,15),ep=1)
    texte(d,(167,21),"Makuhari",F(CBI,10),ep=1)
    texte(d,(167,33),"Messe, Chiba !",F(CBI,10),ep=1)
    texte(d,(120,63),"LE JAPAN GAME SHOW",F(CB,12),contour=(15,15,15),ep=0)

def badge_archives(img):
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((24*S,10*S,150*S,52*S),radius=10*S,fill=(15,15,15,250),outline=(200,200,200,255),width=1*S)
    texte(d,(87,31),"IMAGES D'ARCHIVES",F(CBI,12),ep=0)

def boite_rouge(img):
    calque=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(calque)
    d.rectangle((302*S,220*S,452*S,324*S),fill=(225,10,15,255))
    calque=calque.filter(ImageFilter.GaussianBlur(3*S))
    a=np.array(calque); a[...,3]=np.where(a[...,3]>0,np.minimum(255,a[...,3].astype(int)*2),0).astype(np.uint8)
    calque=Image.fromarray(a)
    d=ImageDraw.Draw(calque)
    d.rectangle((306*S,224*S,448*S,320*S),fill=(205,0,10,255))
    texte(d,(377,240),"INFO",F(CB,12),ep=0)
    texte(d,(377,253),"CHOC !!",F(CB,12),ep=0)
    for k,l in enumerate(["UNE INCROYABLE","SUPER CONSOLE","DÉBARQUE !"]):
        texte(d,(377,276+k*13),l,F(CBI,11),ep=0)
    img.alpha_composite(calque)

def fini(img,nom):
    img.resize((W,H),Image.LANCZOS).save(nom)

a=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); badge_aujourdhui(a); boite_rouge(a); fini(a,'ovA.png')
c=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); badge_archives(c); boite_rouge(c); fini(c,'ovC.png')

# écran de caractéristiques : image anglaise propre, colonnes verticales et note traduites
import cv2
e=np.array(Image.open('/tmp/spec_en.png').convert('RGB'))
m=np.zeros(e.shape[:2],np.uint8)
z=e[20:290,400:479]; m[20:290,400:479]=(z.max(-1)>45)
z=e[288:322,320:479]; m[288:322,320:479]=(z.max(-1)>45)
m=cv2.dilate(m,np.ones((3,3),np.uint8))
e=cv2.inpaint(e,m,3,cv2.INPAINT_TELEA)
sp=Image.fromarray(e).resize((W*S,H*S),Image.LANCZOS)
d=ImageDraw.Draw(sp)
d.line((437*S,30*S,437*S,275*S),fill=(150,150,150),width=S)
fa=F(ADV,13)
for col,(x,mot) in enumerate([(422,"NOUVELLE ÈRE"),(452,"DU CYBERJEU")]):
    for k,ch in enumerate(mot):
        if ch!=' ':
            texte(d,(x,40+k*19.5),ch,fa,fill=(175,175,180),ep=0)
texte(d,(400,298),"*PEUT DIFFÉRER DU",F(ADV,7),fill=(170,170,175),ep=0)
texte(d,(400,310),"PRODUIT RÉEL",F(ADV,7),fill=(170,170,175),ep=0)
sp.resize((W,H),Image.LANCZOS).save('spec_fr.png')
