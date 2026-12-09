from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
code=Path(r'work/civic_red_detail_audit.py').read_text()
code=code.replace('2004-Honda-Civic-Coupe-Red','2004-Honda-Civic-Coupe-Detail-Revision').replace('civic-red-overlap-probe.json','civic-v4-clearance-report.json').replace("'revision':3","'revision':4")
exec(code,globals())
audit_result=result
# A dedicated scene makes the underside inspectable without having to hide the studio floor.
original=bpy.context.scene;original.name='Civic - Exterior'
inspection=bpy.data.scenes.get('Civic - Underbody inspection') or bpy.data.scenes.new('Civic - Underbody inspection')
for name in ['Civic.Body','Civic.Glazing','Civic.Trim','Civic.Lights','Civic.Wheels','Civic.Interior','Civic.Underbody']:
    col=bpy.data.collections.get(name)
    if col and col.name not in inspection.collection.children:inspection.collection.children.link(col)
cam=bpy.data.objects['Camera - Underbody']
if cam.name not in inspection.objects:inspection.collection.objects.link(cam)
for name in ['Inspection underside softbox A','Inspection underside softbox B']:
    source=bpy.data.objects[name];newname=name.replace('Inspection underside','Underbody scene')
    obj=bpy.data.objects.get(newname)
    if obj is None:
        obj=source.copy();obj.data=source.data.copy();obj.name=newname;inspection.collection.objects.link(obj)
    obj.hide_render=False
for obj in bpy.data.collections['Civic.Studio'].objects:
    if obj.type=='LIGHT' and not obj.name.startswith('Inspection underside') and obj.name not in inspection.objects:inspection.collection.objects.link(obj)
inspection.camera=cam;inspection.world=original.world
inspection.render.engine='CYCLES';inspection.cycles.device='GPU';inspection.cycles.samples=64;inspection.cycles.use_denoising=True
inspection.render.resolution_x=1920;inspection.render.resolution_y=1200;inspection.render.resolution_percentage=100
inspection.view_settings.view_transform=original.view_settings.view_transform;inspection.view_settings.look=original.view_settings.look;inspection.view_settings.exposure=original.view_settings.exposure
inspection.render.filepath=str(OUT/'Civic_Detailed_Underbody.png')
inspection.unit_settings.system='METRIC';inspection.unit_settings.scale_length=1
original.cycles.preview_samples=24
root=bpy.data.objects['Civic 2004 EX - Vehicle']
root['modeling_note']='Full-scale photo and OEM-diagram based visual reconstruction. Solid roof, red finish, fitted window joints, revised rear and modeled mechanical underside. Detailed dimensions remain approximate.'
root['inspection_scene']='Civic - Underbody inspection'
original.camera=bpy.data.objects['Camera - Rear three quarter']
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        s=area.spaces.active;s.use_local_camera=False;s.camera=original.camera;s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=10;s.region_3d.view_camera_offset=(0,0);s.shading.type='RENDERED';s.shading.use_scene_lights=True;s.shading.use_scene_world=True;s.overlay.show_overlays=False
notes=OUT/'MODEL_NOTES.md'
text=notes.read_text(encoding='utf-8')
text+='\n## Inspecting the underside in Blender\n\nSelect **Civic - Underbody inspection** in Blender\'s scene menu. This shares the same vehicle geometry and provides an underside camera and lights, with the studio floor excluded. Return to **Civic - Exterior** for the normal studio view.\n'
notes.write_text(text,encoding='utf-8')
block=bpy.data.texts.get('Civic Model Notes');block.clear();block.write(text)
save()
result={'roof_coverage_samples':775,'roof_holes':audit_result['roof_coverage']['missing_surface_samples'],'geometry_sanity':audit_result['geometry_sanity'],'clearance_pairs':audit_result['targeted_clearance_check']['checked_pairs'],'clearance_intersections':audit_result['targeted_clearance_check']['intersections'],'inspection_scene':inspection.name,'saved':bpy.data.filepath}
