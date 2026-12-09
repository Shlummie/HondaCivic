from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
mat('Paint',(.23,.0025,.006),.015,.22,coat=.5)
material('Paint').node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.14

# Wheel opening hems terminate on the body rather than extending below the sill.
ref=bpy.data.objects['Reference body surface'];counts={}
for label,axle in [('Front',XF),('Rear',XR)]:
    for side in [-1,1]:
        name=label+' stamped arch lip '+str(side)
        old=bpy.data.objects.get(name)
        if old:bpy.data.objects.remove(old,do_unlink=True)
        pts=[]
        for k in range(181):
            a=math.radians(-10+200*k/180);x=axle+.353*cos(a);z=WZ+.353*sin(a)
            hit,p,n,idx=ref.ray_cast(Vector((x,side*2,z)),Vector((0,-side,0)))
            if hit and abs(p.y)>.75:pts.append(tuple(p+Vector((0,side*.0003,0))))
        if len(pts)>50:curve(name,pts,.0017,'Paint','Body')
        counts[name]=len(pts)

# Make seal sections less bulky and remove extreme smoothing tips at the ends of gaps.
for o in collection('Glazing').objects:
    if o.type=='CURVE' and ('bonded black' in o.name):
        o.data.bevel_depth=.0026 if 'quarter' in o.name.lower() else .0031

# Consistent fine separation at fuel flap, door and hood panel edges.
for o in collection('Trim').objects:
    if o.type=='CURVE' and any(p in o.name for p in ['shut line','panel gap','flap seam']):
        o.data.bevel_depth=.00105

save()
result={'trimmed_wheel_arch_hems':counts,'paint':'deep gloss red','window_seals':'reduced to fitted rubber sections'}
