import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
WORK=Path(r'work')
issues={r['object']:r for r in json.loads((WORK/'civic-bug-audit-before-details.json').read_text()) if 'object' in r}
repairs=[]
for level in [0,1,2]:
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)]
    for o in [o for o in root.children_recursive if o.type=='MESH']:
        m=o.data;issue=issues[o.name];drop=set(issue['degenerate_face_ids']);flips={i for c in issue['inward_components'] for i in c['face_ids']};patches=[]
        if issue['nonmanifold_edge_ids']:
            bm=bmesh.new();bm.from_mesh(m);bm.edges.ensure_lookup_table();bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();visited=set()
            for eid in issue['nonmanifold_edge_ids']:
                v=bm.edges[eid].verts[0]
                if v.index in visited:continue
                group={v};todo=[v];visited.add(v.index)
                while todo:
                    a=todo.pop()
                    for e in a.link_edges:
                        b=e.other_vert(a)
                        if b.index not in visited:visited.add(b.index);group.add(b);todo.append(b)
                fs={f.index for v in group for f in v.link_faces};drop.update(fs)
                side=-1 if sum(v.co.y for v in group)<0 else 1
                source=('Satin black B pillar ' if 'Exterior' in o.name else 'Tail lamp red outer cover ')+str(side)
                patch=next(p for p in bpy.data.scenes['Civic audit repair parts'].objects if p.get('audit_source_name')==source)
                patches.append((patch,2 if 'Exterior' in o.name else 35))
            bm.free()
        if not (drop or flips or patches or issue['loose_vertices'] if 'loose_vertices' in issue else drop or flips or patches or issue['loose_vertex_ids'] or issue['loose_edge_ids']):
            continue
        old_tri=len(m.loop_triangles);old_vertices=len(m.vertices);vs=[];fs=[];uvs={u.name:[] for u in m.uv_layers};normals=[];smooth=[];matids=[];mapping={}
        cn=[n.vector.copy() for n in m.corner_normals]
        for f in m.polygons:
            if f.index in drop:continue
            loops=list(f.loop_indices)
            if f.index in flips:loops.reverse()
            face=[]
            for li in loops:
                vi=m.loops[li].vertex_index
                if vi not in mapping:mapping[vi]=len(vs);vs.append(tuple(m.vertices[vi].co))
                face.append(mapping[vi]);normal=cn[li]
                if f.index in flips:normal=Vector((0,0,0))
                elif not all(math.isfinite(k) for k in normal) or normal.length<.1:normal=f.normal.copy()
                else:normal=normal.normalized()
                normals.append(tuple(normal))
                for uv in m.uv_layers:uvs[uv.name].extend(tuple(uv.data[li].uv))
            fs.append(tuple(face));smooth.append(f.use_smooth);matids.append(f.material_index)
        for patch,tile in patches:
            pm=patch.data;pm.update();start=len(vs);tr=o.matrix_world.inverted()@patch.matrix_world;nt=tr.to_3x3().inverted().transposed()
            vs.extend(tuple(tr@v.co) for v in pm.vertices);pcn=[n.vector.copy() for n in pm.corner_normals]
            for f in pm.polygons:
                fs.append(tuple(start+i for i in f.vertices));smooth.append(f.use_smooth);matids.append(0)
                for li in f.loop_indices:
                    normals.append(tuple((nt@pcn[li]).normalized()));p=patch.matrix_world@pm.vertices[pm.loops[li].vertex_index].co
                    for name in uvs:
                        if name=='MaterialPaletteUV':uvs[name].extend(((tile%8+.5+.12*p.x/2.5+.04*p.z/1.5)/8,(tile//8+.5+.12*p.y/1.1+.025*p.z/1.5)/8))
                        else:uvs[name].extend((.0015,.0015))
        data=bpy.data.meshes.new(m.name+' repaired');data.from_pydata(vs,[],fs);data.update()
        for mt in m.materials:data.materials.append(mt)
        for f,sm,mi in zip(data.polygons,smooth,matids):f.use_smooth=sm;f.material_index=mi
        for name,uv in uvs.items():data.uv_layers.new(name=name).data.foreach_set('uv',uv)
        data.normals_split_custom_set(normals);o.data=data;data.calc_loop_triangles()
        repairs.append({'object':o.name,'removed_faces':len(drop),'reversed_faces':len(flips),'replacement_parts':len(patches),'vertices_before':old_vertices,'vertices_after':len(data.vertices),'triangles_after':len(data.loop_triangles)})
scene=bpy.data.scenes['Civic audit repair parts']
for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.scenes.remove(scene)
result={'repairs':repairs}
(WORK/'civic-bug-mesh-repairs.json').write_text(json.dumps(repairs,indent=2))
