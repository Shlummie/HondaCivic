import bpy,json,re,math
from pathlib import Path
from collections import defaultdict
from mathutils import Matrix,Vector
work=Path(r'work')
reports=[]
for level in [0,1,2]:
    scene=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=scene
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)];col=bpy.data.collections['Civic.Optimized.LOD'+str(level)]
    objects=[o for o in root.children_recursive if o.type=='MESH'];groups=defaultdict(list)
    for o in objects:
        n=o['source_name'];cat=o['source_category'];wid=re.search(r'\b(FL|FR|RL|RR)\b',n)
        if n=='Continuous exterior body shell':key='Body'
        elif n.startswith(('Wheel inner painted well','Factory front brake caliper')):key='Underbody'
        elif wid:key='Wheel '+wid.group(1)
        elif cat=='Civic.Interior':key='Interior'
        elif cat=='Civic.Underbody':key='Underbody'
        elif cat=='Civic.Glazing' and o.get('uses_transmission'):key='Windows'
        elif o.get('uses_transmission'):key='Lamp lenses'
        else:key='Exterior details'
        # Preserve the source lens shadow behavior while batching compatible parts.
        key+=( ' - no shadow' if not o.visible_shadow else '')
        groups[key].append(o)
    total=0;draws=0;group_data=[]
    for key,parts in groups.items():
        wid=re.match(r'Wheel (FL|FR|RL|RR)',key)
        parent=bpy.data.objects['LOD'+str(level)+' - Wheel '+wid.group(1)] if wid else root
        transform=parent.matrix_world.copy() if wid else Matrix.Identity(4);inv=transform.inverted()
        vs=[];fs=[];matidx=[];smooth=[];materials=[];normals=[];uv0=[];uv1=[];source_names=[]
        for o in parts:
            m=o.data;m.update();base=len(vs);matrix=inv@o.matrix_world;nm=matrix.to_3x3().inverted().transposed()
            vs.extend(tuple(matrix@v.co) for v in m.vertices)
            remap={}
            for i,mt in enumerate(m.materials):
                if mt not in materials:materials.append(mt)
                remap[i]=materials.index(mt)
            p0=m.uv_layers.get('MaterialPaletteUV');p1=m.uv_layers.get('BodyNormalUV')
            cn=[n.vector.copy() for n in m.corner_normals]
            for f in m.polygons:
                fs.append(tuple(base+i for i in f.vertices));matidx.append(remap[f.material_index]);smooth.append(f.use_smooth)
                for li in f.loop_indices:
                    normals.append(tuple((nm@cn[li]).normalized()))
                    uv0.extend(tuple(p0.data[li].uv) if p0 else (.5,.5))
                    uv1.extend(tuple(p1.data[li].uv) if p1 else (.5,.5))
            source_names.append(o['source_name'])
        data=bpy.data.meshes.new('Civic LOD'+str(level)+' '+key+' mesh');data.from_pydata(vs,[],fs);data.update()
        for mt in materials:data.materials.append(mt)
        for f,mi,sm in zip(data.polygons,matidx,smooth):f.material_index=mi;f.use_smooth=sm
        data.normals_split_custom_set(normals)
        data.uv_layers.new(name='MaterialPaletteUV').data.foreach_set('uv',uv0)
        if key=='Body' and level==0:data.uv_layers.new(name='BodyNormalUV').data.foreach_set('uv',uv1)
        # Strip empty material slots so exported submesh counts remain low.
        used=sorted({f.material_index for f in data.polygons});mats=list(data.materials);indices=[f.material_index for f in data.polygons]
        data.materials.clear()
        for i in used:data.materials.append(mats[i])
        rem={k:i for i,k in enumerate(used)}
        for f,i in zip(data.polygons,indices):f.material_index=rem[i]
        obj=bpy.data.objects.new('LOD'+str(level)+' - '+key,data);col.objects.link(obj);obj.parent=parent;obj.matrix_world=transform
        obj.visible_shadow=parts[0].visible_shadow;obj['source_parts']=source_names;obj['lod_level']=level
        data.calc_loop_triangles();tris=len(data.loop_triangles);total+=tris;draws+=len(used)
        group_data.append({'mesh':obj.name,'triangles':tris,'material_primitives':len(used),'source_parts':len(parts)})
        for o in parts:bpy.data.objects.remove(o,do_unlink=True)
    root['triangle_count']=total;root['mesh_count']=len(groups);root['material_primitive_count']=draws
    reports.append({'level':level,'triangles':total,'meshes':len(groups),'material_primitives':draws,'groups':group_data})
    (work/'civic-optimize-batching-progress.json').write_text(json.dumps(reports,indent=2))
bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD0']
result={'levels':[{k:r[k] for k in ['level','triangles','meshes','material_primitives']} for r in reports]}
