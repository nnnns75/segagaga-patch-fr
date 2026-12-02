import sys,glob,os
from PIL import Image,ImageDraw
def planche(fichiers,sortie,case=256,cols=6):
    rows=(len(fichiers)+cols-1)//cols
    P=Image.new('RGB',(cols*case,rows*(case+14)),(255,0,255))
    D=ImageDraw.Draw(P)
    for k,f in enumerate(fichiers):
        im=Image.open(f).convert('RGBA'); im.thumbnail((case,case))
        x=(k%cols)*case; y=(k//cols)*(case+14)
        bg=Image.new('RGBA',im.size,(60,60,60,255)); bg.alpha_composite(im)
        P.paste(bg.convert('RGB'),(x,y+14))
        D.rectangle([x,y,x+case,y+13],fill=(0,0,0)); D.text((x+2,y+1),os.path.basename(f)[:-4]+' %dx%d'%Image.open(f).size,fill=(255,255,0))
    P.save(sortie)
if __name__=='__main__':
    planche(sys.argv[2:],sys.argv[1])
