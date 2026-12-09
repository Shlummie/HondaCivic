from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
for side in [-1,1]:
    for name in ['Door side glass','Coupe rear quarter glass']:
        obj=bpy.data.objects[name+' bonded black frit '+str(side)]
        for v in obj.data.vertices:v.co.y+=side*.0015
        obj.data.update()
    # The door's soft upper trim closes the cabin edge below the window seat.
    first=[];second=[]
    for k in range(80):
        x=lerp(-.74,.46,k/79);z=interp([(-.74,.929),(-.42,.942),(.12,.959),(.46,.969)],x)-.015
        exterior=Vector(cabin_project(x,z,side,0))
        first.append((x,exterior.y-side*.016,z-.004))
        second.append((x,exterior.y-side*.105,z-.014))
    obj=strip('Interior door upper cap '+str(side),first,second,'Cabin charcoal','Interior')
    s=obj.modifiers.new('Padded upper trim depth','SOLIDIFY');s.thickness=.018;s.offset=-1
    bevel(obj,.002,3)
mat('Red lens',(.56,.025,.035),0,.085,.96,.10)
mat('Red backing',(.32,.007,.011),.12,.30)
mat('Red optic',(.14,.002,.004),.30,.25)
save()
result={'black_window_border_surface_clearance_mm':1.5,'door_upper_trim_pieces':2,'rear_lens_material':'transparent red molded plastic'}
