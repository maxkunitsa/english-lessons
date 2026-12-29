import sys,glob,os
from PIL import Image
src,dst=sys.argv[1:3]
G={}
for f in glob.glob(src+'/*.png'):
    n=os.path.basename(f)[:-4]
    if n in('m','m1','m2') or 'slippers' in n or 'cheer' in n: continue
    if n.startswith('bg_'): Image.open(f).convert('RGB').save(f'{dst}/{n}.webp',quality=82,method=6); continue
    k=n.rsplit('_',1)[0] if n.rsplit('_',1)[-1] in('open','closed','happy') else n
    G.setdefault(k,[]).append((n,Image.open(f).convert('RGBA')))
for k,L in G.items():
    b=[im.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox() for _,im in L]; s=L[0][1].size
    B=(max(0,min(x[0] for x in b)-4),max(0,min(x[1] for x in b)-4),min(s[0],max(x[2] for x in b)+4),min(s[1],max(x[3] for x in b)+4))
    for n,im in L: im.crop(B).save(f'{dst}/{n}.webp',quality=86,method=6,alpha_quality=90)
i=Image.open(src+'/cat_a_open.png').convert('RGBA'); bg=Image.new('RGBA',i.size,(44,138,134,255)); bg.alpha_composite(i); w=i.size[0]; bg.convert('RGB').crop((int(w*.12),0,int(w*.88),int(w*.76))).resize((180,180)).save(dst+'/icon.png')
