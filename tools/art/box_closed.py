import re,sys
src=open('pack_b.py').read(); i=src.rindex("if __name__"); 
exec(compile(src[:i]+'''
@S(18,30)
def box_closed():
    bk,fr=boxparts(); H=1.55
    FB((-.68,0,H+.03),(1.34,2.0,.07),CB,n=16000,bevel=.03); FB((.68,0,H+.03),(1.34,2.0,.07),CB,n=16000,bevel=.03)
    box((0,0,H+.075),(.34,2.02,.02),m=M('#f0cc8a'),bevel=.005)
'''+src[i:],'pack_b.py','exec'))
