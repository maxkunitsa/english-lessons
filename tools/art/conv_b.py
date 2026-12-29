import sys,os; sys.argv=['x','0','0','0']
from PIL import Image
import re
O='/home/user/repo/assets/img/w'; N=[a or b for a,b in re.findall(r"@S\([^)]*?(?:name='(\w+)')?\)\ndef (\w+)",open('pack_b.py').read())]
bb=lambda im:im.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox()
tot=0
for n in N:
    im=Image.open(f'out2/{n}.png').convert('RGBA'); b=bb(Image.open('out2/box.png').convert('RGBA')) if n.startswith('box') else bb(im)
    im=im.crop((max(0,b[0]-4),max(0,b[1]-4),min(im.width,b[2]+4),min(im.height,b[3]+4))); im.thumbnail((420,420),Image.LANCZOS); im.save(f'{O}/{n}.webp',quality=84,method=6); tot+=os.path.getsize(f'{O}/{n}.webp')
print(len(N),tot//1024,'KB',Image.open(O+'/box.webp').size,Image.open(O+'/box_front.webp').size); open('/tmp/bn','w').write(' '.join(N))
