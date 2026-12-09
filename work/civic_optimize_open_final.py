import bpy
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
assert bpy.data.filepath==str(OUT/'2004_Honda_Civic_Coupe_Optimized.blend')
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
scene.camera=bpy.data.objects['Camera - Front three quarter']
scene.render.filepath=str(OUT/'Civic_Optimized_Front.png');scene.render.resolution_x=1600;scene.render.resolution_y=1022
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.type='MATERIAL';area.spaces.active.overlay.show_overlays=False
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.use_local_camera=False
        area.spaces.active.camera=scene.camera
        area.spaces.active.shading.use_scene_world=True;area.spaces.active.shading.use_scene_lights=True
text=bpy.data.texts.get('Civic Optimized Model Notes') or bpy.data.texts.new('Civic Optimized Model Notes');text.clear();text.write((OUT/'README.md').read_text())
for level in [0,1,2]:
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)];tri=0
    for o in root.children_recursive:
        if o.type=='MESH':o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
    root['triangle_count']=tri
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_Coupe_Optimized.blend'),compress=True)
result={'file':bpy.data.filepath,'scene':scene.name,'detailed_source_not_loaded':bpy.data.objects.get('Continuous exterior body shell') is None,'scenes':[s.name for s in bpy.data.scenes]}
