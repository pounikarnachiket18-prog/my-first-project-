import sys; from people import *
reset(); sky((.5,.55,.6),.35); setup(res=(1500,1000),samples=40,pct=70); g=mat('g',(.28,.28,.29),.7); box((0,0,-.05),(20,20,.1),g); box((0,3,3),(20,.1,8),g)
P=[cast(n).place((-1.9+.95*i,0,0),0).pose() for i,n in enumerate(('mother','larry','shopA','shopB','staff'))]
light('AREA',(-3,-4,4),330,(1,.9,.8),2,(0,0,1)); light('AREA',(4,-2,3),110,(.6,.75,1),2,(0,0,1)); c=camera()
aim(c,(0,-6.5,1.3),(0,0,.95),75); bpy.context.scene.render.filepath=sys.argv[1]+'/cast.png'; bpy.ops.render.render(write_still=True)
bpy.context.scene.render.resolution_x=1000
aim(c,(-1.45,-2.2,1.6),(-1.42,0,1.52),75); bpy.context.scene.render.filepath=sys.argv[1]+'/face.png'; bpy.ops.render.render(write_still=True)
