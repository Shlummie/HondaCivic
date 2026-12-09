import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
m=bpy.data.objects['Continuous exterior body shell'].data;bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
ref=bpy.data.objects['Reference body surface'];ref.data.calc_loop_triangles();tree=BVHTree.FromPolygons([v.co for v in ref.data.vertices],[tuple(t.vertices) for t in ref.data.loop_triangles],all_triangles=True)
bad=[]
for e in bm.edges:
    if len(e.link_faces)<3:continue
    faces=[]
    for f in e.link_faces:
        co=f.calc_center_median();q,n,i,d=tree.find_nearest(co)
        faces.append({'center':tuple(co),'area':f.calc_area(),'ref_dot':f.normal.dot(n),'ref_distance':d,'max_vertex_ref_distance':max(tree.find_nearest(v.co)[3] for v in f.verts),'normal':tuple(f.normal),'vertices':len(f.verts)})
    bad.append({'edge':tuple((e.verts[0].co+e.verts[1].co)*.5),'faces':faces})
    if len(bad)==6:break
bm.free();result={'junctions':bad}
