import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
WORK=Path(r'work')
body=bpy.data.objects['LOD0 - Body'];glass=bpy.data.objects['LOD0 - Windows'];trim=bpy.data.objects['LOD0 - Exterior details']
def tree(o):
    m=o.data;m.calc_loop_triangles()
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[t.vertices[:] for t in m.loop_triangles],all_triangles=True)
trees={o.name:tree(o) for o in [body,glass,trim]}
def xy(u,t):return Vector((-.973+(.761)*t+.062*u*u*(1-t)+.008*u*u*t,u*(.726-.147*t)))
poly=[xy(-1+2*i/64,0) for i in range(65)]+[xy(1,i/48) for i in range(1,49)]+[xy(1-2*i/64,1) for i in range(1,65)]+[xy(-1,1-i/48) for i in range(1,48)]
def dist(p):
    best=1e9
    for a,b in zip(poly,poly[1:]+poly[:1]):
        d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));best=min(best,(p-a-d*t).length)
    return best
bm=bmesh.new();bm.from_mesh(body.data)
segments=[]
for e in bm.edges:
    if not e.is_boundary:continue
    a,b=[body.matrix_world@v.co for v in e.verts];p=(a+b)*.5
    if p.z>.88 and dist(Vector(p[:2]))<.00012:segments.append((a.copy(),b.copy()))
bm.free();assert segments
diag=json.loads((WORK/'civic-windshield-diagnostic.json').read_text());camera=Matrix(diag['camera_matrix']);direction=-(camera.to_3x3()@Vector((0,0,1))).normalized()
rows=[];samples=[]
for a,b in segments:
    for t in [.1,.5,.9]:
        p=a.lerp(b,t);g=trees[glass.name].find_nearest(p);e=trees[trim.name].find_nearest(p)
        rows.append({'point':list(p),'glass_distance_m':g[3],'trim_distance_m':e[3]})
        if not (p.y>.35 or p.x>-.24):continue
        tangent=(b-a).normalized();cross=direction.cross(tangent).normalized()
        for offset in [-.004,-.002,0,.002,.004]:
            q=p+cross*offset;origin=q-direction*5;hits=[]
            for name,tr in trees.items():
                loc,n,idx,d=tr.ray_cast(origin,direction,6)
                if loc is not None:hits.append((d,name,loc))
            nearest=min(hits,key=lambda h:h[0]) if hits else None
            samples.append({'point':list(q),'covered':bool(nearest and (nearest[2]-p).length<.035),'object':nearest[1] if nearest else None,'distance_from_seam_m':(nearest[2]-p).length if nearest else None})
result={'windshield_boundary_edges':len(segments),'edge_distance_samples':len(rows),'glass_nearest_distance_mm':[min(r['glass_distance_m'] for r in rows)*1000,max(r['glass_distance_m'] for r in rows)*1000],'trim_nearest_distance_mm':[min(r['trim_distance_m'] for r in rows)*1000,max(r['trim_distance_m'] for r in rows)*1000],'visible_top_and_near_side_seam_ray_samples':len(samples),'uncovered_samples':[r for r in samples if not r['covered']]}
(WORK/'civic-windshield-edge-check.json').write_text(json.dumps(result,indent=2))
