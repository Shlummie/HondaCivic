import bpy,json,math,struct,numpy as np
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
work=OUT.parent.parent/'work'
original_scene=bpy.data.scenes['Civic - Optimized LOD0']
report=json.loads((OUT/'OPTIMIZATION_REPORT.json').read_text())
checks=[]
for level in [0,1,2]:
    expected=report['optimized']['levels'][level]
    before={kind:set(getattr(bpy.data,kind)) for kind in ['objects','meshes','materials','collections','images','node_groups']}
    check_scene=bpy.data.scenes.new('Temporary GLB round trip '+str(level))
    bpy.context.window.scene=check_scene
    try:
        file=OUT/expected['file']
        raw=file.read_bytes();length,kind=struct.unpack_from('<II',raw,12);doc=json.loads(raw[20:20+length])
        assert all('uri' not in i for i in doc['images'])
        assert len(doc['meshes'])==11
        exported_vertices=sum(doc['accessors'][p['attributes']['POSITION']]['count'] for m in doc['meshes'] for p in m['primitives'])
        status=bpy.ops.import_scene.gltf(filepath=str(file))
        assert status=={'FINISHED'}
        bpy.context.view_layer.update()
        imported=list(check_scene.objects);meshes=[o for o in imported if o.type=='MESH']
        triangles=0;arrs=[]
        for o in meshes:
            o.data.calc_loop_triangles();triangles+=len(o.data.loop_triangles)
            arr=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',arr)
            arr=arr.reshape((-1,3));matrix=np.array(o.matrix_world);arr=arr@matrix[:3,:3].T+matrix[:3,3]
            assert np.isfinite(arr).all();arrs.append(arr)
        lo=np.min([a.min(axis=0) for a in arrs],axis=0);hi=np.max([a.max(axis=0) for a in arrs],axis=0)
        error=max(float(np.max(np.abs(lo-np.array(expected['bounds_min'])))),float(np.max(np.abs(hi-np.array(expected['bounds_max'])))))
        mats={m for o in meshes for m in o.data.materials if m}
        imgs=set(bpy.data.images)-before['images']
        assert triangles==expected['triangles'],(level,triangles,expected['triangles'])
        assert len(meshes)==11 and len(imported)==16
        assert len(mats)==(3 if level==0 else 2)
        assert error<.00002
        image_info=[{'name':i.name,'size':list(i.size),'packed':bool(i.packed_file),'has_data':i.has_data,'source':i.source,'users':i.users} for i in imgs]
        (work/'civic-optimize-import-images.json').write_text(json.dumps(image_info,indent=2))
        assert all(i.size[0]>0 for i in imgs if i.users>0),image_info
        wheels=[o for o in imported if o.type=='EMPTY' and 'Wheel' in o.name]
        assert len(wheels)==4 and all(len([c for c in o.children if c.type=='MESH'])==1 for o in wheels)
        if level==0:
            assert any(n.type=='NORMAL_MAP' for m in mats for n in m.node_tree.nodes)
            check_scene.collection.children.link(bpy.data.collections['Civic.Studio'])
            check_scene.world=original_scene.world
            check_scene.camera=bpy.data.objects['Camera - Front three quarter']
            check_scene.render.engine='CYCLES';check_scene.cycles.device='GPU';check_scene.cycles.samples=64;check_scene.cycles.use_denoising=True
            for prop in ['caustics_reflective','caustics_refractive','sample_clamp_indirect','sample_clamp_direct','max_bounces','transmission_bounces','transparent_max_bounces']:
                setattr(check_scene.cycles,prop,getattr(original_scene.cycles,prop))
            for prop in ['view_transform','look','exposure','gamma']:
                setattr(check_scene.view_settings,prop,getattr(original_scene.view_settings,prop))
            check_scene.render.resolution_x=1400;check_scene.render.resolution_y=894;check_scene.render.resolution_percentage=100
            check_scene.render.image_settings.file_format='PNG';check_scene.render.filepath=str(work/'Civic_Optimized_GLB_Check.png')
            bpy.ops.render.render(write_still=True)
            check_scene.camera=bpy.data.objects['Camera - Driver mirror angle']
            check_scene.render.resolution_x=1200;check_scene.render.resolution_y=800
            check_scene.render.filepath=str(work/'Civic_Optimized_GLB_Mirror_Check.png')
            bpy.ops.render.render(write_still=True)
        checks.append({'level':level,'status':'passed','triangles':triangles,'mesh_objects':len(meshes),'objects':len(imported),'materials':len(mats),'embedded_images':len(doc['images']),'exported_vertices':exported_vertices,'maximum_bound_error_m':error,'wheel_pivots':len(wheels),'non_finite_coordinates':False})
        (work/'civic-optimize-reimport-progress.json').write_text(json.dumps(checks,indent=2))
    finally:
        bpy.context.window.scene=original_scene
        for o in set(bpy.data.objects)-before['objects']:bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.scenes.remove(check_scene)
        for kind in ['collections','meshes','materials','node_groups','images']:
            data=getattr(bpy.data,kind)
            for block in set(data)-before[kind]:
                if block.users==0:data.remove(block)
report['round_trip_import']=checks
report['render_validation']='Final source and reimported GLB previews pending visual review.'
(OUT/'OPTIMIZATION_REPORT.json').write_text(json.dumps(report,indent=2))
result={'round_trip_import':checks,'preview':str(work/'Civic_Optimized_GLB_Check.png')}
