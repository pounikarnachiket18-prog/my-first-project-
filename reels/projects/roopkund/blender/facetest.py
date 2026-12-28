import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *; from land import *; import crew as CR, real as RE
who,out,jaw,w,spp,old=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),len(sys.argv)>6
s=reset(); world(zen=(.25,.38,.60),horizon=[(.80,.84,.90),(.55,.68,.85),(.32,.45,.68)],strength=.55); suncard((.75,.85,.62),4.2,(1,.90,.76)); mesh('g',[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],mat('apron',(.30,.29,.27),.9))
J=CR.crew(who); CR.rot(J,neck=(0,3,-6),shL=(9,4,0),shR=(-9,4,0)); E=CR.expression(J,'x',dict(jaw=jaw,brow=.35+jaw/25,lids=jaw/25,gaze=(15,2))); CR.set_expr(E,1.)
if not old: RE.realism(J,who,[E]); RE.cloths()
c=camera(150,None,2.8,90000); look(c,(1.80,.55,1.66),(.03,0,1.645)); render_setup((900,1125),spp,True,int(w/9)); s.cycles.max_bounces=6; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.3; s.cycles.use_adaptive_sampling=True; s.render.filepath=out; bpy.ops.render.render(write_still=True)
