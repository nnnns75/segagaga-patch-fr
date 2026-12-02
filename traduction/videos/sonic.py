import sys; sys.path.insert(0,'/home/claude/outils_sfd')
import fabriquer as F, subprocess, os, numpy as np, cv2
from extraire_st import flux
src='JP/14SONIC.SFD'; tmp='/tmp/fab'; os.makedirs(tmp,exist_ok=True)
p=F.params(src)
F.ecrire_ass([{'debut':99,'fin':156,'fr':"Avec le soutien de la Sonic Team"}],f'{tmp}/st.ass',p)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x336','-r',p['enc'][p['enc'].index('-r')+1],'-i','-',
   '-vf',f"ass={tmp}/st.ass:fontsdir=/usr/share/fonts/truetype/crosextra"]+p['enc']+[f'{tmp}/v.m1v'],stdin=subprocess.PIPE)
for k,j in enumerate(flux(src,480,336)):
    if 97<=k<=156:
        j=j.copy(); z=j[268:316,126:372].astype(int)
        m=(z.min(-1)>170).astype(np.uint8); m=cv2.dilate(m,np.ones((9,9),np.uint8))
        M=np.zeros(j.shape[:2],np.uint8); M[268:316,126:372]=m
        j=cv2.inpaint(j,M,5,cv2.INPAINT_TELEA)
    enc.stdin.write(j.tobytes())
enc.stdin.close(); enc.wait()
print(F.encoder_et_muxer(src,f'{tmp}/v.m1v','sortie/14SONIC.SFD',p))
