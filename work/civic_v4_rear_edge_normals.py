from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
ref=bpy.data.objects['Reference body surface'].data;ref.calc_loop_triangles();tri=[tuple(t.vertices) for t in ref.loop_triangles]
tree=BVHTree.FromPolygons([v.co.copy() for v in ref.vertices],tri,all_triangles=True)
def normal(co):
    p,n,idx,d=tree.find_nearest(co);a,b,c=[ref.vertices[k] for k in tri[idx]]
    return barycentric_transform(p,a.co,b.co,c.co,a.normal,b.normal,c.normal).normalized()
for name in ['Rear quarter and bumper formed skin','Rear deck and trunk crown']:
    o=bpy.data.objects[name];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=m.name)
    ns=[]
    for p in o.data.polygons:
        for li in p.loop_indices:
            v=o.data.vertices[o.data.loops[li].vertex_index];w=max(0,min(1,(v.co.x-1.595)/.29));w=w*w*(3-2*w)
            a=normal(v.co);b=v.normal.copy()
            if a.dot(p.normal)<0:a=-a
            nn=a.lerp(b,w).normalized()
            if abs(p.normal.x)>.94 and p.center.x<1.596:nn=p.normal
            ns.append(tuple(nn))
    o.data.normals_split_custom_set(ns)
bpy.context.scene['inspect_underbody']=False
exec(Path(r'work/civic_v4_view_setup.py').read_text(),globals())
save()
result={'rear_sheet_edge_normals_finished':True}
