from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import barycentric_transform
obj=bpy.data.objects['Continuous exterior body shell'];data=obj.data
data.calc_loop_triangles();oldv=[v.co.copy() for v in data.vertices];oldt=[tuple(t.vertices) for t in data.loop_triangles];oldn=[tuple(data.corner_normals[k].vector.copy() for k in t.loops) for t in data.loop_triangles]
oldtree=BVHTree.FromPolygons(oldv,oldt,all_triangles=True)
ref=bpy.data.objects['Reference body surface'];ref.data.calc_loop_triangles();reftris=[tuple(t.vertices) for t in ref.data.loop_triangles]
reftree=BVHTree.FromPolygons([v.co.copy() for v in ref.data.vertices],reftris,all_triangles=True)
with bpy.data.libraries.load(r'work/civic-v6-edit-source.blend',link=False) as (a,b):
    b.objects=['Formed body shell','Headlamp aperture correction skin -1','Headlamp aperture correction skin 1']
vs=[];fs=[]
for i,o in enumerate([obj]+b.objects):
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
    if i<2:bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(-1.46,0,0),plane_no=(1,0,0),dist=1e-7,clear_inner=i==0,clear_outer=i==1)
    if i:
        distances={v:reftree.find_nearest(v.co)[3] for v in bm.verts};dead=[]
        for f in bm.faces:
            p=f.calc_center_median()
            if i>1 or (-2.19<p.x<-1.48 and .36<abs(p.y)<.82 and .59<p.z<.85):
                q,n,idx,d=reftree.find_nearest(p)
                if max(distances[v] for v in f.verts)>.00012 or f.normal.dot(n)<.20:dead.append(f)
        bmesh.ops.delete(bm,geom=dead,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.verts.ensure_lookup_table();bm.verts.index_update();start=len(vs)
    vs.extend(v.co.copy() for v in bm.verts);fs.extend(tuple(start+v.index for v in f.verts) for f in bm.faces);bm.free()
for o in b.objects:bpy.data.objects.remove(o,do_unlink=True)
# Reuse the explicit weld helper, without invoking the earlier geometry builder.
source=Path(r'work/civic_v6_finish_body.py').read_text()
exec(source[source.index('def weld('):source.index('vs,fs=weld(vs,fs,.000025)')],globals())
vs,fs=weld(vs,fs,.000025)
data.clear_geometry();data.from_pydata(vs,[],fs);data.validate();data.update()
# Insert existing boundary samples into adjacent face edges before the last weld.
exec(source[source.index('bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.verts.index_update()'):source.index('# Discard the tiny disconnected remnants')].replace('bm.from_mesh(m)','bm.from_mesh(data)'),globals())
data.clear_geometry();data.from_pydata(vs,[],fs);data.validate();data.update()
normals=[]
for v in data.vertices:
    p=v.co;n=v.normal.copy()
    if p.x<-1.4599:
        q,qn,i,d=reftree.find_nearest(p)
        if d<.001:
            a,b,c=[ref.data.vertices[k] for k in reftris[i]];n=barycentric_transform(q,a.co,b.co,c.co,a.normal,b.normal,c.normal).normalized()
    else:
        q,qn,i,d=oldtree.find_nearest(p)
        if d<.0001:n=barycentric_transform(q,*[oldv[k] for k in oldt[i]],*oldn[i]).normalized()
    normals.append(tuple(n))
for f in data.polygons:f.use_smooth=True
data.normals_split_custom_set_from_vertices(normals)
save();result={'vertices':len(data.vertices),'faces':len(data.polygons),'front_restored_from':'preserved v5 body and aperture surfaces'}
