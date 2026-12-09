import bpy,json
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
for level,width,height,file in [(0,1600,1022,'Civic_Optimized_Front.png'),(1,1000,639,'Civic_Optimized_LOD1.png')]:
    s=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=s
    s.camera=bpy.data.objects['Camera - Front three quarter'];s.render.resolution_x=width;s.render.resolution_y=height;s.render.filepath=str(OUT/file)
    bpy.ops.render.render(write_still=True)
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.camera=scene.camera;space.use_local_camera=False
        space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=5;space.region_3d.view_camera_offset=(0,0)
        space.overlay.show_overlays=False;space.shading.type='MATERIAL';space.shading.use_scene_world=True;space.shading.use_scene_lights=True
bpy.ops.object.select_all(action='DESELECT')
root=bpy.data.objects['Civic 2004 - Optimized LOD0'];root.select_set(True);bpy.context.view_layer.objects.active=root
for level in [0,1,2]:
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)];tri=0
    for o in root.children_recursive:
        if o.type=='MESH':o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
    root['triangle_count']=tri
notes=bpy.data.texts.get('Civic Optimized Model Notes') or bpy.data.texts.new('Civic Optimized Model Notes');notes.clear();notes.write((OUT/'README.md').read_text());notes.use_fake_user=True
purged=bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_Coupe_Optimized.blend'),compress=True)
result={'file':bpy.data.filepath,'scene':scene.name,'scenes':[s.name for s in bpy.data.scenes],'vehicle_triangles':[bpy.data.objects['Civic 2004 - Optimized LOD'+str(i)]['triangle_count'] for i in [0,1,2]],'unused_datablocks_removed':purged,'objects':len(bpy.data.objects),'images':[{'name':i.name,'packed':bool(i.packed_file),'size':list(i.size)} for i in bpy.data.images if i.source=='FILE' and i.users>0]}
