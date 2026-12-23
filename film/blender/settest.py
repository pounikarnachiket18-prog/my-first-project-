import sys; from sets import *
k=sys.argv[1]; reset(); cam=camera(28); O='/tmp/claude-0/s/319548515733/scratchpad/ref/set_'
render_setup((540,960),6,False)
def shot(n,p,t,lens=28):
    cam.data.lens=lens; look(cam,p,t); update_seq(20); bpy.context.scene.render.filepath=O+n+'.png'; bpy.ops.render.render(write_still=True)
if k=='room':
    command_room(); world((.0,.0,.0)); shot('room',(-5.5,.8,2.6),(12,0,3.5),24); shot('room2',(-.6,-.9,1.55),(8,-1.6,2.0),35)
if k=='decoy':
    world(zen=(.02,.03,.06),horizon=[(.05,.07,.12),(.03,.05,.09)]); sun((50,0,60),3,(.7,.8,1)); decoy_jki(); shot('decoy',(3.2,6.2,1.2),(0,0,0),40); shot('decoy2',(1.5,-6.5,1.6),(0,0,0),40)
if k=='ground':
    world(zen=(.05,.08,.16),horizon=[(.35,.22,.14),(.18,.17,.2)]); sun((72,0,40),3,(1,.75,.5)); g=camo_mat('camo_in'); g=mat('ingreen',(.075,.085,.04),.75,noise=.45,nscale=.6)
    a,p=s400_launcher(g); p.rotation_euler=(0,-math.radians(88),0); b,t=s400_radar(g); b.location=(-4,14,0); c,tr,el,M=akash_launcher(g); c.location=(12,9,0); el.rotation_euler=(0,-.6,0)
    J=soldier_in(); J['root'].location=(13,3,0); walk(J,1.); q=person(mat('gsuit',(.10,.13,.07),.9),head='pilot'); q['root'].location=(13,1.6,0); q=person(mat('iafb',(.09,.12,.2),.9),head='defender',vest=mat('hiv',(.75,.32,.02),.7)); q['root'].location=(13,.4,0)
    strip(-900,900,-900,900,0,mat('dirt',(.14,.115,.08),.95,noise=.4,nscale=.2,bump=.5)); shot('sam',(27,-7,2.2),(2,3,4.2),30); shot('people',(17,1.0,1.4),(13,1.7,1.0),40)
if k=='base':
    world(zen=(.03,.05,.12),horizon=[(.42,.20,.09),(.16,.12,.15)]); sun((84,0,70),1.2,(1,.55,.3)); airbase(); a,_=rafale(); a.location=(20,175,2.05); a.rotation_euler=(0,0,-1.57); b,_=su30(); b.location=(-30,175,2.55); b.rotation_euler=(0,0,-1.57); haze((.13,.10,.11),2600); shot('base',(-150,-60,70),(60,170,0),24); shot('base2',(12,148,1.6),(10,190,4),26)
if k=='kash':
    o,h=mountains(); world(zen=(.10,.20,.45),horizon=[(.55,.45,.38),(.35,.40,.50)]); sun((66,0,115),4,(1,.8,.6)); r=np.random.default_rng(1); P=[(x,y,float(h(x,y)[0])) for x,y in zip(r.uniform(-1500,2500,2600),r.uniform(-1600,1600,2600)) if h(x,y)[0]>22]; trees(P[:1500],'conifer'); 
    for i in range(26): x,y=r.uniform(-300,900),r.uniform(-60,330); kashmir_house(x,y,float(h(x,y)[0]),r.uniform(0,3),r)
    road([(x,-30+60*math.sin(x/200)) for x in range(-900,2000,20)],hf=h,z=1.); haze((.36,.42,.52),7000,1800); shot('kash',(-900,-150,170),(600,120,120),28)
if k=='town':
    world(zen=(.02,.035,.08),horizon=[(.16,.13,.12),(.07,.08,.12)]); sun((55,0,200),.9,(.6,.72,1)); strip(-5000,5000,-5000,5000,-.05,mat('dirt',(.14,.115,.08),.95,noise=.4,nscale=.02)); pk_town(0,150,26,20,2); haze((.06,.07,.10),900); shot('town',(-60,-70,42),(20,160,0),28)
if k=='clouds':
    world(zen=(.004,.008,.022),horizon=[(.05,.08,.15),(.02,.035,.08)]); cloud_sea(); sun((70,0,180),2.2,(.6,.74,1)); stars(); moon((.0,1,.42),20000,2600); a,_=su30(gear_down=False); a.location=(0,200,900); a.rotation_euler=(0,0,.4); haze((.035,.055,.11),6000); shot('clouds',(0,-10,900),(0,400,960),40)
