import sys
from PIL import Image
for n in sys.argv[1:]:
    im=Image.open(f'/home/user/art/out2/{n}.png').convert('RGBA'); b=im.getchannel('A').point(lambda v:255 if v>12 else 0).getbbox()
    im=im.crop((max(0,b[0]-4),max(0,b[1]-4),min(im.width,b[2]+4),min(im.height,b[3]+4))); im.thumbnail((420,420),Image.LANCZOS); im.save(f'/home/user/repo/assets/img/w/{n}.webp',quality=84,method=6)
