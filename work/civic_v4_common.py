from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Detail-Revision')
OUT.mkdir(exist_ok=True)
MODEL_STEM='2004_Honda_Civic_Coupe_Detailed'
root=bpy.data.objects['Civic 2004 EX - Vehicle']
def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(MODEL_STEM+'.blend')))
def remove_names(names):
    for name in names:
        obj=bpy.data.objects.get(name)
        if obj:bpy.data.objects.remove(obj,do_unlink=True)
def smooth_mesh(obj):
    for poly in obj.data.polygons:poly.use_smooth=True
    return obj
def camera(name,location,target,ortho=None,lens=60):
    obj=bpy.data.objects.get(name)
    if obj is None:
        obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        collection('Studio').objects.link(obj)
    obj.location=location;aim(obj,target)
    obj.data.type='ORTHO' if ortho else 'PERSP'
    if ortho:obj.data.ortho_scale=ortho
    obj.data.lens=lens;obj.data.clip_start=.015;obj.data.clip_end=300
    return obj
