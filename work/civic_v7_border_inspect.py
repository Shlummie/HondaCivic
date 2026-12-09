import bpy,bmesh,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
work=Path(r'work')
ref=bpy.data.objects['Reference body surface'];ref.data.calc_loop_triangles()
tree=BVHTree.FromPolygons([v.co.copy() for v in ref.data.vertices],[tuple(t.vertices) for t in ref.data.loop_triangles],all_triangles=True)
body=bpy.data.objects['Continuous exterior body shell'];bm=bmesh.new();bm.from_mesh(body.data);bm.normal_update()
items=[]
for e in bm.edges:
    p=sum((v.co for v in e.verts),Vector())*.5
    if (e.is_boundary and p.x< -2.045 and abs(p.y)<.501 and .598<p.z<.814) or (not e.is_manifold and not e.is_boundary):
        q,n,i,d=tree.find_nearest(p);r,nn,ii,dd=tree.ray_cast(Vector((-4,p.y,p.z)),Vector((1,0,0)),3)
        items.append({'p':list(p),'faces':len(e.link_faces),'nearest_distance':d,'front_x_distance':p.x-r.x if r else None,'face_centers':[list(f.calc_center_median()) for f in e.link_faces]})
bm.free();(work/'civic-v7-border-diagnostics.json').write_text(json.dumps(items,indent=2))
result={'edges':[p for p in items if p['faces']>2 or p['front_x_distance'] is None or abs(p['front_x_distance'])>.0001],'total_boundary_candidates':len(items)}
