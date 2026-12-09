import bpy
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=16
        space.region_3d.view_camera_offset=(0,0)
        space.shading.type='MATERIAL'
        space.shading.use_scene_world=True
        space.shading.use_scene_lights=True
bpy.ops.wm.save_as_mainfile(filepath=r'outputs/2004-Honda-Civic-Coupe/2004_Honda_Civic_EX_Coupe.blend')
result={'saved':bpy.data.filepath,'scene':bpy.context.scene.name,'camera':bpy.context.scene.camera.name}
