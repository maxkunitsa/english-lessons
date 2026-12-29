import sys,os
from PIL import Image
from pack_a_sheet import load,crop
D='/home/user/repo/assets/img/w/'
for n in sys.argv[1:]:
    im=load('out2',n); im=im if n.startswith('pencil') else crop(im)
    im.thumbnail((420,420),Image.LANCZOS); im.save(D+n+'.webp',quality=84,method=6); print(n,im.size,os.path.getsize(D+n+'.webp')//1024,'KB')
