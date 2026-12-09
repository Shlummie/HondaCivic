from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

def source_normals(ref):
    data=ref.data;data.calc_loop_triangles()
    tri=[tuple(t.vertices) for t in data.loop_triangles]
    tree=BVHTree.FromPolygons([v.co.copy() for v in data.vertices],tri,all_triangles=True)
    def normal(co):
        p,n,idx,dist=tree.find_nearest(co)
        a,b,c=[data.vertices[i] for i in tri[idx]]
        nn=barycentric_transform(p,a.co,b.co,c.co,a.normal,b.normal,c.normal)
        return nn.normalized()
    return normal

# Preserve the designed smooth envelope at open panel edges without rounding them into the aperture.
for name,refname in [('Formed body shell','Reference body surface'),('Continuous roof and A B C pillar shell','Reference roof envelope')]:
    obj=bpy.data.objects[name];ref=bpy.data.objects[refname]
    for mod in list(obj.modifiers):
        if mod.type in ['DATA_TRANSFER','BEVEL','EDGE_SPLIT']:obj.modifiers.remove(mod)
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    for mod in list(obj.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
    normal=source_normals(ref);norms=[]
    for poly in obj.data.polygons:
        rim=(name.startswith('Continuous') and poly.material_index==1)
        for li in poly.loop_indices:
            v=obj.data.vertices[obj.data.loops[li].vertex_index]
            nn=normal(v.co)
            if nn.dot(poly.normal)<0:nn=-nn
            if rim:nn=poly.normal
            norms.append(tuple(nn))
    obj.data.normals_split_custom_set(norms)
    obj.data.update()
    # Small ray offset addresses the shadow terminator on the photo-fitted crown.
    if hasattr(obj,'cycles'):obj.cycles.shadow_terminator_geometry_offset=.02

# Cleanly terminate quarter-window trim on the inside of the glass.
for side in [-1,1]:
    obj=bpy.data.objects['Coupe rear quarter glass bonded black reveal '+str(side)]
    p=[Vector(p.co[:3]) for p in obj.data.splines[0].points]
    lower=[v for v in p if v.z<1.012 and .60<v.x<1.18]
    lower.sort(key=lambda v:v.x)
    if lower:
        inner=[tuple(v+Vector((0,-side*.012,-.010))) for v in lower]
        outer=[tuple(v+Vector((0,-side*.002,-.003))) for v in lower]
        strip('Quarter glass inner belt finish '+str(side),inner,outer,'Black trim','Interior')
save()
result={'applied_panel_edge_normals':True,'saved':bpy.data.filepath}
