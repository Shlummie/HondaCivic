from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
scene=bpy.context.scene
under=bool(scene.get('inspect_underbody',False))
for name,loc,power,size in [('Inspection underside softbox A',(-2,-3,-3),1400,4),('Inspection underside softbox B',(3,1,-2),1100,3.5)]:
    obj=bpy.data.objects.get(name)
    if obj is None:
        data=bpy.data.lights.new(name,'AREA');obj=bpy.data.objects.new(name,data);collection('Studio').objects.link(obj)
    obj.location=loc;aim(obj,(0,0,.3));obj.data.energy=power;obj.data.shape='DISK';obj.data.size=size;obj.hide_render=not under;obj.hide_set(not under)
bpy.data.objects['Studio ground'].hide_render=under
scene.camera=bpy.data.objects['Camera - Underbody' if under else 'Camera - Rear three quarter']
scene.render.resolution_x=1600;scene.render.resolution_y=1050
scene.cycles.samples=64
for obj in collection('Studio').objects:
    if obj.type=='CAMERA':obj.data.clip_end=300
result={'underbody_inspection':under,'camera':scene.camera.name}
