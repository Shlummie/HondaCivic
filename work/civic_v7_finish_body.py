from pathlib import Path
exec(Path(r'work/civic_v7_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
o=bpy.data.objects['Continuous exterior body shell'];m=o.data
m.calc_loop_triangles();oldverts=[v.co.copy() for v in m.vertices];oldtris=[tuple(t.vertices) for t in m.loop_triangles]
cn=[n.vector.copy() for n in m.corner_normals];tn=[tuple(cn[i] for i in t.loops) for t in m.loop_triangles]
tree=BVHTree.FromPolygons(oldverts,oldtris,all_triangles=True)
bm=bmesh.new();bm.from_mesh(m)
dead=set()
for e in bm.edges:
    if len(e.link_faces)>2:
        p=sum((v.co for v in e.verts),Vector())*.5
        assert p.x< -2.1 and .49<abs(p.y)<.52 and .61<p.z<.63,tuple(p)
        f=max(e.link_faces,key=lambda f:f.calc_center_median().x)
        assert f.calc_center_median().x> -2.0
        dead.add(f)
bmesh.ops.delete(bm,geom=list(dead),context='FACES')
visited=set();groups=[]
for v in bm.verts:
    if v in visited:continue
    todo=[v];g={v};visited.add(v)
    while todo:
        a=todo.pop()
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in visited:visited.add(b);g.add(b);todo.append(b)
    groups.append(g)
small=[g for g in groups if len(g)<100]
for g in small:bmesh.ops.delete(bm,geom=list(g),context='VERTS')
target=Vector((-2.114966,.5,.755609))
seed=min((e for e in bm.edges if e.is_boundary),key=lambda e:((e.verts[0].co+e.verts[1].co)*.5-target).length)
todo=list(seed.verts);seen=set(todo);edges={seed}
while todo:
    a=todo.pop()
    for e in a.link_edges:
        if not e.is_boundary:continue
        edges.add(e);b=e.other_vert(a)
        if b not in seen:seen.add(b);todo.append(b)
size=[max(v.co[i] for v in seen)-min(v.co[i] for v in seen) for i in range(3)]
filled=0
if max(size)<.035 and len(edges)<40:
    new=bmesh.ops.holes_fill(bm,edges=list(edges),sides=40)['faces'];filled=len(new)
    for f in new:
        f.normal_update()
        if f.normal.x>0:f.normal_flip()
bm.to_mesh(m);bm.free();m.update()
normals=[]
for v in m.vertices:
    q,n,i,d=tree.find_nearest(v.co)
    normals.append(tuple(barycentric_transform(q,*[oldverts[k] for k in oldtris[i]],*tn[i]).normalized()))
for f in m.polygons:f.use_smooth=True
m.normals_split_custom_set_from_vertices(normals)
save()
result={'removed_internal_wall_faces':len(dead),'removed_disconnected_vertex_counts':[len(g) for g in small],'last_boundary_loop_edges':len(edges),'last_boundary_loop_size':size,'filled_small_holes':filled}
