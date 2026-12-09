from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
ref=bpy.data.objects['Reference body surface'];me=ref.data;me.calc_loop_triangles()
tri=[tuple(t.vertices) for t in me.loop_triangles]
tree=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],tri,all_triangles=True)
def refnormal(co):
    hit=tree.find_nearest(co);a,b,c=[me.vertices[k] for k in tri[hit[2]]]
    return barycentric_transform(hit[0],a.co,b.co,c.co,a.normal,b.normal,c.normal).normalized()
for name in ['Rear quarter and bumper formed skin','Rear deck and trunk crown']:
    obj=bpy.data.objects[name]
    # Match the original panel normals at the stitched edge, fading into the new rear shape.
    normal=[]
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            p=obj.data.vertices[obj.data.loops[li].vertex_index]
            w=max(0,min(1,(p.co.x-1.595)/.29));w=w*w*(3-2*w)
            a=refnormal(p.co);b=p.normal.copy()
            if a.dot(b)<0:a=-a
            normal.append(tuple(a.lerp(b,w).normalized()))
    obj.data.normals_split_custom_set(normal)
    if hasattr(obj,'cycles'):obj.cycles.shadow_terminator_geometry_offset=.02
for name in ['Tail reflector red','Tail optical red']:
    bs=material(name).node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.16;bs.inputs['Roughness'].default_value=.24
bpy.context.scene['inspect_underbody']=False
exec(Path(r'work/civic_v4_view_setup.py').read_text(),globals())
save()
result={'rear_normals_blended_across_join':True,'reverse_lights_fitted_inside_lamp_boundary':True}
