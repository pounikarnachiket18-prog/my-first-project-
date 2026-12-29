"""cover image.  python cover45.py FRAME.png OUT.jpg"""
import sys; F,O=sys.argv[1:3]; sys.argv=['x','.','/nonexistent','.']
import json,builtins,io; _o=builtins.open; builtins.open=lambda p,*a,**k: io.StringIO('[]') if str(p).startswith('/nonexistent') else _o(p,*a,**k)
from assemble45 import *; builtins.open=_o
im=Image.fromarray(grade(cv2.imread(F),0)[...,::-1]).convert('RGBA')
for t,s,y in(('EIFFEL TOWER',134,385),('SE BHI UNCHA',134,525),('PUL!',190,705)): put(im,[(t,fla(s),YL)],W/2,y,1,14)
im.convert('RGB').save(O,quality=95)
