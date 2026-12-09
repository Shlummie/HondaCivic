import bpy,bmesh,json,math,datetime,numpy as np
from pathlib import Path
from collections import Counter
from mathutils.bvhtree import BVHTree
WORK=Path(r'work')
tag='before' if not (WORK/'civic-bug-audit-before.json').exists() else 'after'
if tag=='before':
    backup=WORK/'civic-bug-audit-backup';backup.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(backup/'2004_Honda_Civic_Coupe_before_bug_audit.blend'),copy=True,compress=True)
reports=[];details=[]
for level in [0,1,2]:
    scene=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=scene
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)]
    meshes=[o for o in root.children_recursive if o.type=='MESH'];trees={};tris={};coords={};objects=[]
    for o in meshes:
        m=o.data;m.calc_loop_triangles()
        arr=np.array([o.matrix_world@v.co for v in m.vertices]);tt=np.array([t.vertices[:] for t in m.loop_triangles],dtype=np.int32)
        tri_points=arr[tt];cross=np.cross(tri_points[:,1]-tri_points[:,0],tri_points[:,2]-tri_points[:,0]);areas=np.linalg.norm(cross,axis=1)*.5
        face_degenerate=[p.index for p in m.polygons if p.area<1e-14]
        degtri=np.where(areas<1e-14)[0].tolist();normals=np.array([n.vector for n in m.corner_normals]);normal_lengths=np.linalg.norm(normals,axis=1)
        bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
        loose_v=[v.index for v in bm.verts if not v.link_faces];loose_e=[e.index for e in bm.edges if not e.link_faces]
        nonmanifold=[e.index for e in bm.edges if len(e.link_faces)>2]
        inconsistent=[e.index for e in bm.edges if e.is_manifold and not e.is_contiguous]
        visited=set();components=[]
        for v in bm.verts:
            if v.index in visited:continue
            group={v};todo=[v];visited.add(v.index)
            while todo:
                a=todo.pop()
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b.index not in visited:visited.add(b.index);group.add(b);todo.append(b)
            fs={f for v in group for f in v.link_faces};es={e for v in group for e in v.link_edges}
            closed=bool(fs) and all(len(e.link_faces)==2 for e in es)
            point=next(iter(group)).co
            vol=sum((f.verts[0].co-point).dot((f.verts[i].co-point).cross(f.verts[i+1].co-point))/6 for f in fs for i in range(1,len(f.verts)-1)) if closed else None
            if closed and vol < -1e-12:
                components.append({'vertices':len(group),'faces':len(fs),'signed_volume':vol,'face_ids':sorted(f.index for f in fs),'bounds_min':[min(v.co[k] for v in group) for k in range(3)],'bounds_max':[max(v.co[k] for v in group) for k in range(3)]})
        boundary=sum(e.is_boundary for e in bm.edges);bm.free()
        keys=Counter(tuple(sorted(p.vertices)) for p in m.polygons);duplicates=sum(v-1 for v in keys.values() if v>1)
        test=m.copy();validation_changes=test.validate(verbose=False,clean_customdata=False);bpy.data.meshes.remove(test)
        uv_errors={};tile_crossings=[]
        for uv in m.uv_layers:
            ua=np.array([v.uv[:] for v in uv.data]);uv_errors[uv.name]=int(np.size(ua)-np.isfinite(ua).sum())
            if uv.name=='MaterialPaletteUV':
                for f in m.polygons:
                    cells={tuple(int(k*8) for k in uv.data[i].uv) for i in f.loop_indices}
                    if len(cells)>1:tile_crossings.append(f.index)
        rec={'object':o.name,'triangles':len(tt),'vertices':len(arr),'nonfinite_coordinates':int(np.size(arr)-np.isfinite(arr).sum()),'invalid_normals':int((~np.isfinite(normal_lengths)|(normal_lengths<.99)|(normal_lengths>1.01)).sum()),'zero_area_triangles':len(degtri),'zero_area_faces':len(face_degenerate),'loose_vertices':len(loose_v),'loose_edges':len(loose_e),'duplicate_faces':duplicates,'nonmanifold_edges_gt2_faces':len(nonmanifold),'inconsistent_winding_edges':len(inconsistent),'boundary_edges':boundary,'inward_closed_components':len(components),'mesh_validate_would_change':validation_changes,'invalid_uv_values':uv_errors,'palette_tile_crossings':len(tile_crossings),'missing_material_slots':sum(mt is None for mt in m.materials),'negative_transform':o.matrix_world.determinant()<0}
        objects.append(rec)
        details.append({'object':o.name,'degenerate_triangle_ids':degtri,'degenerate_face_ids':face_degenerate,'loose_vertex_ids':loose_v,'loose_edge_ids':loose_e,'nonmanifold_edge_ids':nonmanifold,'inconsistent_edge_ids':inconsistent,'inward_components':components,'tile_crossing_face_ids':tile_crossings})
        trees[o.name]=BVHTree.FromPolygons(arr.tolist(),tt.tolist(),all_triangles=True);coords[o.name]=arr;tris[o.name]=tt
    body='LOD'+str(level)+' - Body';pairs=[]
    for o in meshes:
        if o.name==body or not ('Windows' in o.name or 'Wheel ' in o.name or 'Lamp lenses - no shadow' in o.name):continue
        hits=trees[body].overlap(trees[o.name])
        if hits:
            points=[coords[body][tris[body][i]].mean(axis=0).tolist() for i,j in hits[:12]]
            pairs.append({'objects':[body,o.name],'overlapping_triangle_pairs':len(hits),'sample_body_points':points,'triangle_pairs':hits[:300]})
    selfhits=trees[body].overlap(trees[body]);independent=[]
    for a,b in selfhits:
        if a>=b or set(tris[body][a])&set(tris[body][b]):continue
        independent.append((a,b))
    reports.append({'level':level,'objects':objects,'body_contact_candidates':pairs,'body_nonadjacent_overlap_candidates':len(independent)})
    details.append({'body':body,'self_intersection_triangle_pairs':independent})
bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD0']
payload={'time':datetime.datetime.now().isoformat(),'filepath':bpy.data.filepath,'levels':reports,'cameras':[o.name for o in bpy.data.objects if o.type=='CAMERA']}
(WORK/('civic-bug-audit-'+tag+'.json')).write_text(json.dumps(payload,indent=2))
(WORK/('civic-bug-audit-'+tag+'-details.json')).write_text(json.dumps(details,indent=2))
result={'audit':str(WORK/('civic-bug-audit-'+tag+'.json')),'levels':[{'level':r['level'],'triangles':sum(o['triangles'] for o in r['objects']),'zero_area_triangles':sum(o['zero_area_triangles'] for o in r['objects']),'loose_vertices':sum(o['loose_vertices'] for o in r['objects']),'duplicate_faces':sum(o['duplicate_faces'] for o in r['objects']),'nonmanifold_edges_gt2_faces':sum(o['nonmanifold_edges_gt2_faces'] for o in r['objects']),'inconsistent_winding_edges':sum(o['inconsistent_winding_edges'] for o in r['objects']),'inward_closed_components':sum(o['inward_closed_components'] for o in r['objects']),'invalid_normals':sum(o['invalid_normals'] for o in r['objects']),'palette_crossings':sum(o['palette_tile_crossings'] for o in r['objects']),'body_contact_pairs':[(p['objects'][1],p['overlapping_triangle_pairs']) for p in r['body_contact_candidates']],'body_self_overlap_candidates':r['body_nonadjacent_overlap_candidates']} for r in reports],'cameras':payload['cameras']}
