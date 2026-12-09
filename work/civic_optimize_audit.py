import bpy,bmesh,json,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
work=Path(r'work')
root=bpy.data.objects['Civic 2004 - Optimized LOD0'];dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
    m=o.data;m.calc_loop_triangles()
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
body=bpy.data.objects['LOD0 | Continuous exterior body shell'];source=bpy.data.objects['Continuous exterior body shell'];bt=tree(body);st=tree(source)
bm=bmesh.new();bm.from_mesh(body.data)
bad=sum(not e.is_manifold and not e.is_boundary for e in bm.edges);bounds=sum(e.is_boundary for e in bm.edges)
visited=set();components=[]
for v in bm.verts:
    if v in visited:continue
    q=[v];g={v};visited.add(v)
    while q:
        a=q.pop()
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in visited:visited.add(b);g.add(b);q.append(b)
    components.append(len(g))
bm.free()
dist=[]
for v in list(source.data.vertices)[::5]:
    p,n,i,d=bt.find_nearest(v.co);dist.append(d)
targets=['Front windshield','Rear heated glass']+[n+' '+str(s) for s in [-1,1] for n in ['Door side glass','Coupe rear quarter glass','OEM headlamp smooth clear lens','Tail lamp red outer cover','OEM mirror painted cap','OEM mirror reflective glass']]
intersections=[]
for name in targets:
    o=bpy.data.objects.get('LOD0 | '+name)
    if not o:continue
    hits=bt.overlap(tree(o))
    if hits:intersections.append({'part':name,'triangle_pairs':len(hits)})
objects=[o for o in root.children_recursive if o.type=='MESH'];finite=[];degenerate=[]
for o in objects:
    o.data.calc_loop_triangles()
    if any(not all(math.isfinite(c) for c in v.co) for v in o.data.vertices):finite.append(o.name)
    if not len(o.data.polygons):degenerate.append(o.name)
report={'triangles':sum(len(o.data.loop_triangles) for o in objects),'mesh_parts':len(objects),'body':{'components':components,'boundary_edges':bounds,'nonmanifold_edges':bad,'sampled_high_to_low_distance_m':{'samples':len(dist),'mean':float(np.mean(dist)),'p95':float(np.percentile(dist,95)),'maximum':max(dist)}},'body_clearances_checked':len(targets),'body_intersections':intersections,'nonfinite_objects':finite,'empty_objects':degenerate}
(work/'civic-optimize-audit.json').write_text(json.dumps(report,indent=2))
result=report
