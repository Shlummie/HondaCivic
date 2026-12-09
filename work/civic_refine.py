from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())
ref=bpy.data.objects['Reference body surface']
misses=[]
def cast(co,axis,side=1,offset=.002):
    co=Vector(co)
    if axis=='front':origin=Vector((-4,co.y,co.z));direction=Vector((1,0,0));idx=0;s=-1
    elif axis=='rear':origin=Vector((4,co.y,co.z));direction=Vector((-1,0,0));idx=0;s=1
    elif axis=='top':origin=Vector((co.x,co.y,3));direction=Vector((0,0,-1));idx=2;s=1
    else:origin=Vector((co.x,side*3,co.z));direction=Vector((0,-side,0));idx=1;s=side
    ok,p,n,i=ref.ray_cast(origin,direction)
    if ok:co[idx]=p[idx]+s*offset
    return co

for obj in bpy.context.scene.objects:
    name=obj.name
    if obj.type=='MESH' and any(name.startswith(s) for s in ['Clear 2004 facelift headlight lens','Headlamp graphite housing','Amber outer front marker']):
        offset=-.026 if name.startswith('Headlamp graphite') else .005
        for vertex in obj.data.vertices:vertex.co=cast(vertex.co,'front',offset=offset)
    if obj.type=='MESH' and any(name.startswith(s) for s in ['Triangular rear red lens','Rear red reflector backing']):
        for vertex in obj.data.vertices:vertex.co=cast(vertex.co,'rear',offset=.004)
    if obj.type=='MESH' and name.startswith('Coupe tail lamp side wrap'):
        side=1 if name.endswith(' 1') else -1
        for vertex in obj.data.vertices:vertex.co=cast(vertex.co,'side',side,offset=.004)
    if obj.type=='MESH' and any(name.startswith(s) for s in ['Door side glass ','Coupe rear quarter glass ']):
        side=1 if name.endswith(' 1') else -1
        for v in obj.data.vertices:v.co.y=side*(.788-.395*(v.co.z-.89))
    if obj.type=='CURVE' and any(name.startswith(s) for s in ['Long coupe door shut line','Side pressed character line','Front bumper to fender join','Rear bumper to quarter join','Rolled rocker edge','Fuel filler flap seam']):
        side=-1 if ('-1' in name or name.startswith('Fuel')) else 1
        for spline in obj.data.splines:
            for p in spline.points:
                co=cast(p.co[:3],'side',side,.0007);p.co=(*co,1)
    if obj.type=='CURVE' and any(name.startswith(s) for s in ['Hood panel gap','Hood pressed ridge']):
        for spline in obj.data.splines:
            for p in spline.points:
                co=cast(p.co[:3],'top',offset=.0007);p.co=(*co,1)
    if obj.type=='CURVE' and name.startswith('Headlight body gasket'):
        for spline in obj.data.splines:
            for p in spline.points:p.co=(*cast(p.co[:3],'front',offset=.004),1)
    if obj.type=='CURVE' and name.startswith('Tail lamp black gasket'):
        for spline in obj.data.splines:
            for p in spline.points:p.co=(*cast(p.co[:3],'rear',offset=.003),1)
    if obj.type=='CURVE' and name.startswith('Tail lamp side wrap gasket'):
        side=1 if name.endswith(' 1') else -1
        for spline in obj.data.splines:
            for p in spline.points:p.co=(*cast(p.co[:3],'side',side,.003),1)
    if obj.type=='MESH':obj.data.update()

roof_keys=[(-.25,1.357),(-.04,1.391),(.22,HEIGHT),(.41,1.395),(.60,1.381),(.76,1.361)]
def sun_position(co):
    x,y,z=co;w=interp([(-.25,.604),(.2,.594),(.76,.613)],x)
    return (x,y,min(HEIGHT,interp(roof_keys,x))-.035*(y/w)**2+.002)
sun=bpy.data.objects['EX glass moonroof'];sun.data.materials.clear();sun.data.materials.append(material('Sunroof glass'))
for v in sun.data.vertices:v.co=sun_position(v.co)
for spline in bpy.data.objects['Moonroof seal'].data.splines:
    for p in spline.points:p.co=(*sun_position(p.co[:3]),1)

mirror=bpy.data.objects['Interior rearview mirror'];mirror.location.x=-.419;mirror.location.z=1.181
stalk=bpy.data.objects['Interior mirror stalk']
for spline in stalk.data.splines:
    for i,p in enumerate(spline.points):p.co=*((-.460,0,1.233) if i==0 else (-.429,0,1.202)),1

# Match handle placement to the finished door skin.
for side in [-1,1]:
    for prefix,offset in [('Door handle finger recess ',.002),('Body colored door handle ',.011),('Door handle key barrel ',.024)]:
        obj=bpy.data.objects[prefix+str(side)];co=obj.location.copy();co=cast(co,'side',side,offset);obj.location=co

sidecam=bpy.data.objects['Camera - Side elevation'];sidecam.location.z=.97;aim(sidecam,(0,0,.70))
bpy.context.scene.view_settings.exposure=-.65
bpy.context.scene.camera=bpy.data.objects['Camera - Front three quarter']
bpy.context.scene.render.resolution_x=1400;bpy.context.scene.render.resolution_y=900
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe.blend'))
result={'stage':'surface fit and glass refinements','objects':len(bpy.context.scene.objects),'changes':['projected lamps onto body skin','projected shut lines onto body skin','flush dark moonroof','planar side glass','interior mirror moved within windshield']}
