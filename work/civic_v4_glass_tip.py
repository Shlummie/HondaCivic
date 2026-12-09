from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
for side in [-1,1]:
    obj=bpy.data.objects['Door side glass '+str(side)];bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0000003,plane_co=(-.851,0,0),plane_no=(1,0,0),clear_inner=True)
    edges=[e for e in bm.edges if e.is_boundary and all(abs(v.co.x+.851)<.000001 for v in e.verts)]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bm.to_mesh(obj.data);bm.free()
save()
result={'front_glass_tips_trimmed_under_mirror_sails':2}
