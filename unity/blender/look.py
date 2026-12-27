import sys,os; R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/../../film/blender',R+'/../../chenab/blender']
from world import *
d=np.load(sys.argv[1]); reset(); me=bpy.data.meshes.new('st'); v,f=d['v'],d['f'][:,::-1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); o=link(bpy.data.objects.new('st',me)); me.materials.append(mat('cl',(.42,.33,.24),.5,.0))
world((.25,.28,.33),1.); s=sun((50,0,-40),4.); light('AREA',(-120,-60,60),120000,(.6,.75,1),60,(0,0,60)); c=camera(50)
K=[((0,-190,50),(0,0,50),55),((-120,-140,55),(0,0,50),55),((-10,-62,92),(0,0,92.5),70),((16,-60,60),(0,0,88),45)]
render_setup((400,711),8,False); sc=bpy.context.scene
for i in map(int,sys.argv[3].split(',')): p,t,l=K[i]; look(c,p,t); c.data.lens=l; sc.render.filepath=f'{sys.argv[2]}{i}.png'; bpy.ops.render.render(write_still=True)
