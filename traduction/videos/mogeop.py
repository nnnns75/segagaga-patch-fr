import sys; sys.path.insert(0,'/home/claude/outils_sfd')
import fabriquer as F, subprocess, os, numpy as np, cv2
from extraire_st import flux
src='JP/27MOGEOP.SFD'; en='EN/27MOGEOP.SFD'; tmp='/tmp/fab'; os.makedirs(tmp,exist_ok=True)
p=F.params(src); fps=p['fps']
def tc(f):
    s=max(0,(f-F.DECALE))/fps; return f"0:{int(s//60):02d}:{s%60:05.2f}"
def ms(n): return int(n*1000/fps)
ST="{\\fnPoppins\\b1\\c&H1EDCFF&\\3c&H00143C&\\bord3\\shad4\\4c&H000000&\\4a&H90&"
ev=[]
def D(a,b,txt,x,y,fs,extra=''):
    ev.append(f"Dialogue: 0,{tc(a)},{tc(b+1)},CA,,0,0,0,,{ST}\\an5\\pos({x},{y})\\fs{fs}{extra}}}{txt}")
pop="\\fscx20\\fscy20\\t(0,300,\\fscx100\\fscy100)"
D(18,53,"Voici",345,95,22,pop); D(18,53,"Mogetan",345,140,50,pop)
D(62,92,"et sa",110,100,22,pop); D(62,92,"Grande",115,138,42,pop); D(62,92,"Sœur",115,178,42,pop); D(62,92,"dans...",150,212,20,pop)
anim=f"\\org(224,170)\\frz80\\fscx4\\fscy4\\t(0,{ms(58)},\\frz0\\fscx100\\fscy100)"
D(95,271,"Pourquoi,",224,120,52,anim); D(95,271,"comment ?",224,175,52,anim); D(95,271,"L'émission du jeu vidéo !",224,225,24,anim)
open(f'{tmp}/op.ass','w').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 448
PlayResY: 336

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CA,Poppins,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,93,100,0,0,1,3,4,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(ev)+"\n")
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','448x336','-r',p['enc'][p['enc'].index('-r')+1],'-i','-',
   '-vf',f"ass={tmp}/op.ass:fontsdir=/usr/share/fonts/truetype/google-fonts"]+p['enc']+[f'{tmp}/v.m1v'],stdin=subprocess.PIPE)
k3=np.ones((9,9),np.uint8)
ZONES=[(15,53,(258,40,448,200)),(58,93,(15,65,235,205)),(93,271,(0,30,448,336))]
for k,(j,e) in enumerate(zip(flux(src,448,336),flux(en,448,336))):
    z=[b for a_,b_,b in ZONES if a_<=k<=b_]
    if z:
        x0,y0,x1,y1=z[0]
        d=(np.abs(j.astype(int)-e.astype(int)).max(-1)>12).astype(np.uint8)
        lim=np.zeros_like(d); lim[y0:y1,x0:x1]=1; d=d*lim
        if d.sum()>100:
            m=cv2.dilate(d,k3)*lim
            j=cv2.inpaint(j,m,9,cv2.INPAINT_TELEA)
    enc.stdin.write(j.tobytes())
enc.stdin.close(); enc.wait()
print(F.encoder_et_muxer(src,f'{tmp}/v.m1v','sortie/27MOGEOP.SFD',p))
