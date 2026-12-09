import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
def geometry(name):
    o=bpy.data.objects[name];e=o.evaluated_get(dg);me=e.to_mesh()
    verts=[o.matrix_world@v.co for v in me.vertices];polys=[list(p.vertices) for p in me.polygons]
    e.to_mesh_clear();return verts,polys,BVHTree.FromPolygons(verts,polys)
def centre(vv,ff,idx):return sum((vv[i] for i in ff[idx]),Vector())/len(ff[idx])
records=[]
for a,b in [('Continuous roof and A B C pillar shell','Door side glass -1'),('Continuous roof and A B C pillar shell','Coupe rear quarter glass -1'),('Tail lamp red outer cover -1','Lower signal reflector -1'),('Tail lamp red outer cover -1','Tail lamp optical ribbing -1')]:
    av,af,at=geometry(a);bv,bf,bt=geometry(b)
    points=[]
    for i,j in at.overlap(bt):
        ac=centre(av,af,i);bc=centre(bv,bf,j)
        points.append({'a_face':i,'b_face':j,'a_centre':list(ac),'b_centre':list(bc)})
    records.append({'a':a,'b':b,'count':len(points),'samples':points[:12],'a_bounds':[[min(p['a_centre'][k] for p in points) for k in range(3)],[max(p['a_centre'][k] for p in points) for k in range(3)]] if points else None})
result={'collisions':records}
