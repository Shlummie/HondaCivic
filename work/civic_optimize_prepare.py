import bpy,json
from pathlib import Path
work=Path(r'work')
source=bpy.context.scene
assert Path(bpy.data.filepath).name=='2004_Honda_Civic_Coupe_Grille_Mirrors.blend'
assert not bpy.data.is_dirty,'Save or inspect any newer user edits before optimizing'
original=bpy.data.objects['Civic 2004 EX - Vehicle']
scene=bpy.data.scenes.new('Civic - Optimized LOD0')
scene.world=source.world
scene.collection.children.link(bpy.data.collections['Civic.Studio'])
col=bpy.data.collections.new('Civic.Optimized.LOD0');scene.collection.children.link(col)
newroot=bpy.data.objects.new('Civic 2004 - Optimized LOD0',None);col.objects.link(newroot)
for k in original.keys():newroot[k]=original[k]
newroot['source_revision']=7;newroot['revision']='8 - optimized for games'
newroot['units']='meters';newroot['forward_axis']='-X';newroot['up_axis']='Z'
for suffix in ['FL','FR','RL','RR']:
    old=bpy.data.objects['Wheel '+suffix+' - 15 inch assembly']
    wheel=bpy.data.objects.new('LOD0 - Wheel '+suffix,None);col.objects.link(wheel);wheel.parent=newroot;wheel.matrix_world=old.matrix_world.copy()
    wheel['axis']='local Y';wheel['wheel_position']=suffix
scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=64;scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1022;scene.render.resolution_percentage=100
scene.view_settings.view_transform=source.view_settings.view_transform;scene.view_settings.look=source.view_settings.look;scene.view_settings.exposure=source.view_settings.exposure
scene.camera=bpy.data.objects['Camera - Front three quarter']
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
for attr in ['transparent_max_bounces','transmission_bounces','max_bounces','glossy_bounces','diffuse_bounces']:
    setattr(scene.cycles,attr,getattr(source.cycles,attr))
scene.render.engine='CYCLES'
bpy.context.window.scene=scene
result={'scene':scene.name,'source_file':bpy.data.filepath,'root':newroot.name,'source_visible_objects':len([o for o in original.children_recursive if not o.hide_render])}
