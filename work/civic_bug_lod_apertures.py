import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
WORK=Path(r'work')
source=bpy.data.objects['LOD0 - Body'];m=source.data;m.calc_loop_triangles();vs=[v.co.copy() for v in m.vertices];ts=[tuple(t.vertices) for t in m.loop_triangles];cn=[n.vector.copy() for n in m.corner_normals];tn=[tuple(cn[i] for i in t.loops) for t in m.loop_triangles];tree=BVHTree.FromPolygons(vs,ts,all_triangles=True)
bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.verts.index_update()
locks={v.index for e in bm.edges if e.is_boundary for v in e.verts};bm.free()
rows=[]
for level,target in [(1,11000),(2,5500)]:
    bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD'+str(level)]
    o=bpy.data.objects['LOD'+str(level)+' - Body'];o.data=m.copy();o.vertex_groups.clear()
    group=o.vertex_groups.new(name='Reduce only away from panel apertures');group.add([i for i in range(len(m.vertices)) if i not in locks],1,'REPLACE')
    mod=o.modifiers.new('Preserve all aperture boundaries','DECIMATE');mod.ratio=target/len(m.loop_triangles);mod.use_collapse_triangulate=True;mod.vertex_group=group.name;mod.vertex_group_factor=1
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);o.vertex_groups.clear()
    data=o.data;data.materials.clear();data.materials.append(bpy.data.materials['Civic Game / Opaque'])
    for f in data.polygons:f.material_index=0
    if data.uv_layers.get('BodyNormalUV'):data.uv_layers.remove(data.uv_layers['BodyNormalUV'])
    normals=[]
    for f in data.polygons:
        for li in f.loop_indices:
            p=data.vertices[data.loops[li].vertex_index].co;hint=p.lerp(f.center,.002);q,n,idx,d=tree.find_nearest(hint)
            normals.append(tuple(barycentric_transform(q,*[vs[k] for k in ts[idx]],*tn[idx]).normalized()))
    data.normals_split_custom_set(normals);data.calc_loop_triangles()
    rows.append({'level':level,'body_triangles':len(data.loop_triangles),'protected_aperture_vertices':len(locks)})
bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD0']
(WORK/'civic-bug-lod-aperture-repairs.json').write_text(json.dumps(rows,indent=2))
result={'protected_lod_bodies':rows}
