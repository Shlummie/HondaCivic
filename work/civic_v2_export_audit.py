import bpy, json, math, numpy as np
from pathlib import Path
from mathutils import Vector

OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Refined')
scene=bpy.context.scene
root=bpy.data.objects['Civic 2004 EX - Vehicle']
sources=[root]+sorted(root.children_recursive,key=lambda o:o.name)
sources=[o for o in sources if not o.hide_render and o.type in {'MESH','CURVE','FONT','EMPTY'}]
depsgraph=bpy.context.evaluated_depsgraph_get()
collection=bpy.data.collections.new('Civic export temporary')
scene.collection.children.link(collection)
copies={};meshes=[];bounds={};vcount=0;tcount=0;invalid=[]
before_count=len(scene.objects)
try:
    for obj in sources:
        data=None
        if obj.type!='EMPTY':
            data=bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph),preserve_all_data_layers=True,depsgraph=depsgraph)
            meshes.append(data)
            data.calc_loop_triangles()
            vcount+=len(data.vertices);tcount+=len(data.loop_triangles)
            arr=np.empty(len(data.vertices)*3,dtype=np.float64)
            data.vertices.foreach_get('co',arr)
            arr=arr.reshape((-1,3))
            matrix=np.array(obj.matrix_world)
            arr=arr@matrix[:3,:3].T+matrix[:3,3]
            if not np.isfinite(arr).all():invalid.append(obj.name)
            if len(arr):bounds[obj.name]={'min':arr.min(axis=0).tolist(),'max':arr.max(axis=0).tolist()}
        dup=bpy.data.objects.new(obj.name+' [GLB]',data)
        collection.objects.link(dup)
        dup.matrix_world=obj.matrix_world.copy()
        if obj.type=='EMPTY':
            for key in obj.keys():
                if key!='_RNA_UI':dup[key]=obj[key]
        copies[obj.name]=dup
    for obj in sources:
        dup=copies[obj.name]
        if obj.parent and obj.parent.name in copies:
            world=dup.matrix_world.copy();dup.parent=copies[obj.parent.name];dup.matrix_world=world
    if invalid:raise RuntimeError('Non-finite vertices: '+repr(invalid))
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for obj in copies.values():obj.select_set(True)
    bpy.context.view_layer.objects.active=copies[root.name]
    export_path=OUT/'2004_Honda_Civic_EX_Coupe_Refined.glb'
    status=bpy.ops.export_scene.gltf(filepath=str(export_path),export_format='GLB',use_selection=True,use_active_scene=True,export_apply=False,export_cameras=False,export_lights=False,export_extras=True,export_yup=True,export_animations=False)
    if status!={'FINISHED'} or not export_path.exists():raise RuntimeError('glTF export failed: '+repr(status))
finally:
    for obj in list(collection.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(collection)
    for data in meshes:
        if data.users==0:bpy.data.meshes.remove(data)
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True);bpy.context.view_layer.objects.active=root
    bpy.context.view_layer.update()

body=bounds['Formed body shell']
body_dims=[body['max'][i]-body['min'][i] for i in range(3)]
roof_max=max(bounds[name]['max'][2] for name in ['Continuous roof and A B C pillar shell','EX glass moonroof','Moonroof seal'])
lo=np.min([b['min'] for b in bounds.values()],axis=0)
hi=np.max([b['max'] for b in bounds.values()],axis=0)
wheel_centres={name:list(bpy.data.objects['Wheel '+name+' - 15 inch assembly'].matrix_world.translation) for name in ['FL','FR','RL','RR']}
wheelbase=wheel_centres['RL'][0]-wheel_centres['FL'][0]
track=wheel_centres['FR'][1]-wheel_centres['FL'][1]
missing_images=[i.filepath for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists()]
audit={
    'model':'2004 Honda Civic EX coupe, US specification; refined photo-based reconstruction, revision 2',
    'blender_version':bpy.app.version_string,
    'units':'meters; Blender front = -X, up = Z; GLB converted to Y up',
    'factory_targets_m':{'body_length':175.4*.0254,'body_width_without_mirrors':66.7*.0254,'height':55.1*.0254,'wheelbase':103.1*.0254,'track':57.8*.0254},
    'measured_m':{'body_length':body_dims[0],'body_width_without_mirrors':body_dims[1],'roof_crown_height_above_Z0':roof_max,'wheelbase':wheelbase,'track':track,'total_bounds_with_mirrors_and_trim':{'min':lo.tolist(),'max':hi.tolist(),'size':(hi-lo).tolist()}},
    'wheel_centres_m':wheel_centres,
    'geometry':{'vehicle_objects':len(sources),'mesh_objects':len(bounds),'evaluated_vertices':vcount,'evaluated_triangles':tcount,'non_finite_objects':invalid},
    'missing_external_images':missing_images,
    'export':{'filename':export_path.name,'bytes':export_path.stat().st_size,'studio_excluded':True,'curves_and_text_baked_to_mesh':True,'source_editability_preserved':True},
    'limitations':['Exterior reconstructed from photos; panel curvature and component geometry are approximate, not factory CAD or scan data.','Simplified cabin and underbody; no engine, opening-panel rig, collision setup, UV unwrap or game-ready topology.','Trim and mirrors extend beyond nominal body dimensions. Neutral display plates are decorative.']
}
assert abs(body_dims[0]-175.4*.0254)<.003
assert abs(body_dims[1]-66.7*.0254)<.006
assert abs(wheelbase-103.1*.0254)<.0001
assert abs(track-57.8*.0254)<.0001
assert len(scene.objects)==before_count-0
assert not missing_images
assert all(len(o.data.vertices)>0 for o in sources if o.type=='MESH')
assert abs(roof_max-55.1*.0254)<.007
(OUT/'MODEL_AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
scene.camera=bpy.data.objects['Camera - Front three quarter']
scene.render.resolution_x=1800;scene.render.resolution_y=1150
scene.render.filepath=str(OUT/'Civic_Refined_Front.png')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.type='MATERIAL'
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe_Refined.blend'))
result=audit
