from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
scene=bpy.data.scenes['Civic - Exterior'];bpy.context.window.scene=scene
scene.camera=bpy.data.objects['Camera - Body C pillar']
scene.render.resolution_x=1300;scene.render.resolution_y=1050
scene.render.filepath=str(OUT/'Civic_Continuous_Body_C_Pillar.png')
scene.cycles.preview_samples=64;scene.cycles.use_preview_denoising=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        s=area.spaces.active;s.use_local_camera=False;s.camera=scene.camera
        s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=10;s.region_3d.view_camera_offset=(0,0)
        s.overlay.show_overlays=False;s.shading.type='RENDERED';s.shading.use_scene_world=True;s.shading.use_scene_lights=True
bpy.ops.object.select_all(action='DESELECT');root.select_set(True);bpy.context.view_layer.objects.active=root
save()
result={'file':bpy.data.filepath,'body':bpy.data.objects['Continuous exterior body shell'].name,'old_roof_overlay_present':bpy.data.objects.get('Continuous roof and A B C pillar shell') is not None,'camera':scene.camera.name,'vehicle_components':len(root.children_recursive)}
