import sys; from world import *; import world as W
K=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else sys.argv[1]; out=sys.argv[-1]
P,D,A=build(); s=bpy.context.scene
c=camera(26); c.data.clip_start=.1
if K=='hero': T=train(); T.location.x=8; look(c,(-24,-40,41),(3,4,27.5))
if K=='train': T=train(); T.location.x=-6; c.data.lens=30; look(c,(-1.5,-3.4,37.1),(-9,1,35.6),0)
if K=='build':
    crane(); T=trolley(); [o.__setattr__('hide_render',True) for o in P if abs(o['x'])<SPAN-.1]; D[0].location.x=-37; D[1].location.x=94.5; D[2].hide_render=True
    n=14
    for (sd,i),o in A.items(): o.hide_render=i>=n+(1 if sd<0 else 0)
    stays(n+1,-1); stays(n,1); o=A[(1,n)]; o.hide_render=False; o.location=(6.5,0,38.5); set_trolley(T,6.5,39.2); look(c,(-30,-42,44),(3,4,34)); c.data.lens=22
if K=='under': T=train(); T.location.x=8; c.data.lens=20; look(c,(-3.4,-15,1.1),(3,2,24))
haze(); render_setup((720,1280),8,False); s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.08; s.frame_set(1); s.render.filepath=out; import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RT',K,time.time()-t)
