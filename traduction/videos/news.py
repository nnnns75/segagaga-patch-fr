import sys; sys.path.insert(0,'/home/claude/outils_sfd')
import fabriquer as F, subprocess, os
J=(240,230,40); G=150
def s(a,b,t,x=G): return {'debut':a,'fin':b,'fr':t,'couleur':J,'pos':(x,328)}
sts=[
 s(0,148,"Aujourd'hui, au Japan Game Show\nqui se tient au Makuhari\nMesse de Chiba,"),
 s(153,244,"l'un des leaders du secteur,\nla société Dogma,"),
 s(245,340,"a dévoilé une console\nde jeu révolutionnaire."),
 s(383,472,"Baptisée\n« Dogma M.E.T.2 »,"),
 s(473,568,"cette machine permet de vivre\nles jeux directement\npar le cerveau,"),
 s(569,658,"simplement en la portant\nsur le front."),
 s(667,732,"Une longue file s'est\nformée sur place,"),
 s(733,792,"remplie de visiteurs\nimpatients de l'essayer."),
 s(818,907,"Dogma a déjà lancé\nla production à grande échelle",232),
 s(908,986,"en vue d'une sortie le mois prochain,",232),
 s(992,1103,"et prévoit de vendre 5 millions d'unités\nle seul jour de sa sortie.",232),
 s(1145,1282,"Le vice-président Fool,\nresponsable du développement\nde la console,"),
 s(1283,1370,"a déclaré que cela leur\ndonnerait un avantage décisif"),
 s(1371,1446,"en parts de marché."),
 {'debut':1657,'fin':1722,'fr':"C'est pas vrai... !!"},
]
src='JP/11NEWS.SFD'; tmp='/tmp/fab'; os.makedirs(tmp,exist_ok=True)
p=F.params(src); F.ecrire_ass(sts,f'{tmp}/st.ass',p)
def T(a,b): return "between(t,%.4f,%.4f)"%((a-2.5)/30,(b-1.5)/30)
fc=("[0:v][1:v]overlay=enable='%s'[a];[a][2:v]overlay=enable='%s'[b];"
    "[b][3:v]overlay=enable='%s'[c];"%(T(0,745),T(746,1122),T(1123,1543))+"[c]ass=%s/st.ass:fontsdir=/usr/share/fonts/truetype/crosextra[v]"%tmp)
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-framerate','30','-loop','1','-i','ov/ovA.png','-framerate','30','-loop','1','-i','ov/spec_fr.png','-framerate','30','-loop','1','-i','ov/ovC.png',
  '-filter_complex',fc,'-map','[v]','-frames:v','1725','-an']+p['enc']+[f'{tmp}/v.m1v'],check=True)
print(F.encoder_et_muxer(src,f'{tmp}/v.m1v','sortie/11NEWS.SFD',p))
