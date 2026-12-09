from pathlib import Path
exec(Path(r'work/civic_v5_common.py').read_text(),globals())
trimmed={}
for side in [-1,1]:
    name='Long coupe door shut line '+str(side);obj=bpy.data.objects[name]
    spl=obj.data.splines[0];points=[tuple(p.co[:3]) for p in spl.points]
    first=next(i for i,p in enumerate(points) if p[0]<-.80 and p[2]<.89 and abs(p[1])>.77)
    if first:
        radius=obj.data.bevel_depth;bpy.data.objects.remove(obj,do_unlink=True)
        curve(name,points[first:],radius,'Panel gaps','Trim')
    trimmed[name]=first
save();result={'loose_forward_door_seam_points_removed':trimmed}
