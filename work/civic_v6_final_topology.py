from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
o=bpy.data.objects['Continuous exterior body shell'];m=o.data
saved_normals={loop.vertex_index:m.corner_normals[loop.index].vector.copy() for loop in m.loops}
ref=bpy.data.objects['Reference body surface'];ref.data.calc_loop_triangles();tree=BVHTree.FromPolygons([v.co for v in ref.data.vertices],[tuple(t.vertices) for t in ref.data.loop_triangles],all_triangles=True)
bm=bmesh.new();bm.from_mesh(m);bm.normal_update();bm.verts.ensure_lookup_table();bm.verts.index_update();discard=set()
for e in bm.edges:
    if len(e.link_faces)<3:continue
    ranked=sorted([(f.normal.dot(tree.find_nearest(f.calc_center_median())[1]),f) for f in e.link_faces],key=lambda p:p[0])
    for score,f in ranked[:len(e.link_faces)-2]:
        assert score<.8,(score,tuple(f.calc_center_median()))
        discard.add(f)
vs=[v.co.copy() for v in bm.verts];fs=[tuple(v.index for v in f.verts) for f in bm.faces if f not in discard]
removed=len(discard);bm.free()
rep=list(range(len(vs)))
candidates=[i for i,p in enumerate(vs) if 1.582<p.x<1.597 and .1894<p.z<.1926 and abs(p.y)>.72]
kd=KDTree(len(candidates))
for i,k in enumerate(candidates):kd.insert(vs[k],i)
kd.balance()
for k in candidates:
    for co,i,d in kd.find_range(vs[k],.002):
        j=candidates[i]
        if j<k:rep[k]=min(rep[k],rep[j])
faces=[];seen=set()
for f in fs:
    ids=list(dict.fromkeys(rep[k] for k in f));key=tuple(sorted(ids))
    if len(ids)>=3 and key not in seen:faces.append(ids);seen.add(key)
used=sorted({k for f in faces for k in f});remap={k:i for i,k in enumerate(used)}
m.clear_geometry();m.from_pydata([vs[k] for k in used],[],[tuple(remap[k] for k in f) for f in faces]);m.validate();m.update()
for f in m.polygons:f.use_smooth=True
m.normals_split_custom_set_from_vertices([tuple(saved_normals[k]) for k in used])
save();result={'internal_faces_removed':removed,'lower_edge_vertices_merged':sum(i!=k for i,k in enumerate(rep)),'vertices':len(m.vertices),'faces':len(m.polygons)}
