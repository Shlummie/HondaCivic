import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
def geometry(name):
    o=bpy.data.objects[name];ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();v=[o.matrix_world@x.co for x in m.vertices];f=[tuple(t.vertices) for t in m.loop_triangles];ev.to_mesh_clear();return v,f,BVHTree.FromPolygons(v,f,all_triangles=True)
v,f,t=geometry('Continuous roof and A B C pillar shell');out=[]
for s in [-1,1]:
    a,b,bt=geometry('Door side glass '+str(s));pairs=bt.overlap(t)
    out.append({'side':s,'contacts':[{'glass':[list(a[i]) for i in b[k]],'roof':[list(v[i]) for i in f[j]]} for k,j in pairs]})
result={'contacts':out}
