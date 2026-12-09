from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
body=bpy.data.objects['Formed body shell']
bevels=list(body.modifiers)
for mod in bevels:body.modifiers.remove(mod)
for obj in list(collection('Lights').objects):
    if obj.name.startswith(('Headlight inner black housing','Facelift molded clear headlight cover','Headlight black edge seal')):bpy.data.objects.remove(obj,do_unlink=True)
head=[(.384,.625),(.413,.699),(.515,.761),(.658,.829),(.697,.822),(.759,.786),(.793,.717),(.802,.662),(.727,.637),(.507,.620)]
for side in [-1,1]:
    outline=smooth_points([(0,side*y,z) for y,z in head],8,True)
    boolean_difference(body,prism_x('Facelift lamp wedge pocket',[(y,z) for x,y,z in outline],-2.5,-1.48))
    for name,offset,mt in [('Headlight inner chrome housing',-.045,'Alloy recess'),('Facelift molded clear headlight cover',.0018,'Lamp glass')]:
        obj=patch(name+' '+str(side),[face_project(p,'front',offset) for p in outline],mt,'Lights',rings=35)
        for v in obj.data.vertices:v.co=face_project(v.co,'front',offset)
        obj.data.update()
        if mt=='Lamp glass':applied_solidify(obj,.0012)
    curve('Headlight black edge seal '+str(side),[face_project(p,'front',.0005) for p in outline],.0020,'Panel gaps','Lights',True)
bevel(body,.004,3)
save()
result={'stage':'taller swept facelift headlamp contours'}
