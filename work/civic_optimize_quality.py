import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
work=Path(r'work')
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
root=bpy.data.objects['Civic 2004 - Optimized LOD0'];dg=bpy.context.evaluated_depsgraph_get()
body=bpy.data.objects['LOD0 | Continuous exterior body shell'];src=bpy.data.objects['Continuous exterior body shell']
body.data=src.data.copy()
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table();bm.verts.index_update();bm.normal_update()
locks={v.index for e in bm.edges if e.is_boundary or e.is_manifold and e.calc_face_angle()>math.radians(20) for v in e.verts}
for v in bm.verts:
    p=v.co
    if abs(p.y)>.775 and any(abs(math.hypot(p.x-x,p.z-.3035)-.337)<.023 for x in [-1.405,1.21374]):locks.add(v.index)
bm.free()
vg=body.vertex_groups.new(name='Interior reduction');vg.add([i for i in range(len(body.data.vertices)) if i not in locks],1,'REPLACE')
body.data.calc_loop_triangles();mod=body.modifiers.new('Keep hard body features','DECIMATE');mod.ratio=26000/len(body.data.loop_triangles);mod.use_collapse_triangulate=True;mod.vertex_group=vg.name;mod.vertex_group_factor=1
bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier=mod.name);body.vertex_groups.clear()
glass=[];normal_parts=[]
for o in root.children_recursive:
    if o.type!='MESH':continue
    n=o['source_name'];category=o['source_category']
    # Let the reduced glass sheets produce consistent geometric smooth normals.
    if (category=='Civic.Glazing' and 'glass' in n.lower() and 'bonded' not in n) or n.startswith(('OEM headlamp smooth clear lens','Tail lamp red outer cover','Clear reverse lens cover','OEM mirror reflective glass')):
        o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
        for f in o.data.polygons:f.use_smooth=True
        o.data.update();glass.append(n)
    if o==body or any(k in n for k in ['five-spoke casting','alloy rim barrel','Machined outer rim lip','mirror painted cap','mirror rolled rear bezel']):
        source=bpy.data.objects[n];e=source.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles()
        vs=[v.co.copy() for v in m.vertices];ts=[tuple(t.vertices) for t in m.loop_triangles];ns=[v.vector.copy() for v in m.corner_normals];tn=[tuple(ns[k] for k in t.loops) for t in m.loop_triangles]
        tree=BVHTree.FromPolygons(vs,ts,all_triangles=True);normals=[None]*len(o.data.loops)
        for f in o.data.polygons:
            for li in f.loop_indices:
                p=o.data.vertices[o.data.loops[li].vertex_index].co
                hint=p.lerp(f.center,.001)
                q,norm,idx,d=tree.find_nearest(hint)
                nn=barycentric_transform(q,*[vs[k] for k in ts[idx]],*tn[idx]).normalized()
                normals[li]=tuple(nn)
        o.data.normals_split_custom_set(normals);e.to_mesh_clear();normal_parts.append(n)
bpy.context.view_layer.update()
result={'body_triangles':len(body.data.loop_triangles),'locked_body_vertices':len(locks),'glass_normals_recomputed':glass,'authored_normals_transferred':normal_parts}
(work/'civic-optimize-quality-report.json').write_text(json.dumps(result,indent=2))
