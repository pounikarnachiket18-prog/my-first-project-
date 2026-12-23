import sys; from aircraft import *
which=sys.argv[1]; out=sys.argv[2]
reset(); 
r={'rafale':lambda:rafale()[0],'su30':lambda:su30(brahmos_on=True)[0],'brahmos':lambda:brahmos(),'decoy':lambda:decoy()}[which]()
L={'rafale':15.3,'su30':21.9,'brahmos':8.4,'decoy':6}[which]
world(zen=(.25,.35,.5),horizon=[(.5,.5,.5),(.5,.55,.6)],strength=.8); sun((50,0,130),4)
grid('g',*np.meshgrid([-300,300],[-300,300]),np.full((2,2),-r.get('ground',2.5)),mat('gnd',(.2,.2,.2),.8,noise=.2,nscale=.5))
cam=camera(60); render_setup((900,600),10,False)
for i,(d,h) in enumerate(((  (1,.75),.3),((.02,1),.05),((.03,.1),1.5),((-1,.7),.35))):
    v=Vector((d[0],d[1],h)).normalized()*L*2.35; look(cam,v,(0,0,0)); bpy.context.scene.render.filepath=f'{out}/{which}_{i}.png'; bpy.ops.render.render(write_still=True)
