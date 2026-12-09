import bpy, json, numpy as np
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Red')
original_scene=bpy.context.scene
original_objects=set(bpy.data.objects)
original_meshes=set(bpy.data.meshes)
original_materials=set(bpy.data.materials)
original_collections=set(bpy.data.collections)
check_scene=bpy.data.scenes.new('Civic GLB import verification temporary')
bpy.context.window.scene=check_scene
try:
    status=bpy.ops.import_scene.gltf(filepath=str(OUT/'2004_Honda_Civic_Coupe_Red.glb'))
    if status!={'FINISHED'}:raise RuntimeError('GLB import failed')
    bpy.context.view_layer.update()
    imported=list(check_scene.objects)
    arrays=[]
    for obj in imported:
        if obj.type!='MESH':continue
        arr=np.empty(len(obj.data.vertices)*3,dtype=np.float64)
        obj.data.vertices.foreach_get('co',arr)
        arr=arr.reshape((-1,3));matrix=np.array(obj.matrix_world)
        arrays.append(arr@matrix[:3,:3].T+matrix[:3,3])
    lo=np.min([v.min(axis=0) for v in arrays],axis=0)
    hi=np.max([v.max(axis=0) for v in arrays],axis=0)
    audit=json.loads((OUT/'MODEL_AUDIT.json').read_text(encoding='utf-8'))
    expected=audit['measured_m']['total_bounds_with_mirrors_and_trim']
    error=max(float(np.max(np.abs(lo-np.array(expected['min'])))),float(np.max(np.abs(hi-np.array(expected['max'])))))
    if error>.00002:raise RuntimeError('GLB bounds mismatch: '+str(error))
    if len(imported)!=audit['geometry']['vehicle_objects']:raise RuntimeError('GLB object count mismatch')
    audit['export']['round_trip_import']={'status':'passed','objects':len(imported),'meshes':len(arrays),'maximum_bound_error_m':error,'non_finite_coordinates':any(not np.isfinite(v).all() for v in arrays)}
    (OUT/'MODEL_AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
finally:
    bpy.context.window.scene=original_scene
    for obj in set(bpy.data.objects)-original_objects:bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.scenes.remove(check_scene)
    for col in set(bpy.data.collections)-original_collections:bpy.data.collections.remove(col)
    for data in set(bpy.data.meshes)-original_meshes:
        if data.users==0:bpy.data.meshes.remove(data)
    for mat in set(bpy.data.materials)-original_materials:
        if mat.users==0:bpy.data.materials.remove(mat)
notes=bpy.data.texts.get('Civic Model Notes') or bpy.data.texts.new('Civic Model Notes')
notes.clear();notes.write((OUT/'MODEL_NOTES.md').read_text(encoding='utf-8'))
original_scene.camera=bpy.data.objects['Camera - Front three quarter']
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.use_local_camera=False
        space.camera=original_scene.camera
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=16
        space.region_3d.view_camera_offset=(0,0)
        space.overlay.show_overlays=False
        space.shading.type='MATERIAL'
        space.shading.use_scene_world=True
        space.shading.use_scene_lights=True
bpy.ops.object.select_all(action='DESELECT')
root=bpy.data.objects['Civic 2004 EX - Vehicle'];root.select_set(True);bpy.context.view_layer.objects.active=root
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_Coupe_Red.blend'))
result=audit['export']['round_trip_import']
