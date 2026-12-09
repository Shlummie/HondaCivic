from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
changed=0
for name in ['Formed body shell','Reference body surface']:
    obj=bpy.data.objects[name]
    for v in obj.data.vertices:
        nx=max(-LENGTH/2,min(LENGTH/2,v.co.x))
        if nx!=v.co.x:changed+=1;v.co.x=nx
    obj.data.update()
root=bpy.data.objects['Civic 2004 EX - Vehicle']
root['modeling_note']='Full-scale photo-based revision 2. Principal dimensions checked; panel curvature and small components remain approximate. Simplified interior and underbody.'
root['reference_sources']='Honda 2004 Civic Coupe brochure and factsheet; stock coupe side, front and rear photos. See Civic Model Notes text block.'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=16;space.region_3d.view_camera_offset=(0,0)
        space.shading.type='MATERIAL';space.shading.use_scene_world=True;space.shading.use_scene_lights=True
bpy.context.scene.camera=bpy.data.objects['Camera - Front three quarter']
save()
result={'stage':'nominal length envelope enforced','adjusted_vertices':changed}
