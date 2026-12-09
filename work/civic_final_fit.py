from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())
ref=bpy.data.objects['Reference body surface']
prefixes=['Unified triangular coupe tail lamp','Unified tail lamp perimeter seal','Red brake optic','Clear reverse optic','Subtle red lens ribbing']
for obj in list(bpy.context.scene.objects):
    if any(obj.name.startswith(p) for p in prefixes):bpy.data.objects.remove(obj,do_unlink=True)

mat('Red optic',(.185,.0015,.0025),.03,.25,0,.4)
misses=[]
def theta_surface(theta,z,offset=.009):
    radial=Vector((cos(theta),sin(theta),0))
    centre=Vector((1.10,0,z))
    ok,p,n,i=ref.ray_cast(centre+radial*4,-radial)
    if not ok:
        misses.append([theta,z]);return tuple(centre+radial)
    return tuple(p+radial*offset)

def rear_surface(y,z,offset=.016):
    ok,p,n,i=ref.ray_cast(Vector((4,y,z)),Vector((-1,0,0)))
    return (p.x+offset,y,z) if ok else (rear_x(y,z)+offset,y,z)

for side in [-1,1]:
    outline=[(2.17,.445,.887),(2.10,.610,.866),(1.96,.804,.806),(1.661,.848,.682),(1.907,.831,.658),(2.170,.458,.665)]
    uv=[(math.atan2(side*y,x-1.1),z,0) for x,y,z in outline]
    boundary=smooth_points(uv,16,True)
    centre=sum((Vector(p) for p in boundary),Vector())/len(boundary)
    n=len(boundary);rings=40;v=[];f=[]
    for k in range(rings):
        t=k/rings
        for p in boundary:
            pp=Vector(p).lerp(centre,t)
            v.append(theta_surface(pp.x,pp.y))
        if k:
            a=(k-1)*n;b=k*n
            f.extend((a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n))
    v.append(theta_surface(centre.x,centre.y));a=(rings-1)*n;c=len(v)-1
    f.extend((a+i,a+(i+1)%n,c) for i in range(n))
    mesh('Continuous coupe tail lens '+str(side),v,f,'Red lens','Lights')
    curve('Tail lens perimeter seal '+str(side),[theta_surface(p[0],p[1],.007) for p in boundary],.0021,'Panel gaps','Lights',True)
    for label,y,z,r,mt in [('Internal brake reflector',.558,.814,.044,'Red optic'),('Internal reverse reflector',.514,.724,.033,'Lens white')]:
        border=[rear_surface(side*y+r*cos(2*pi*k/96),z+r*sin(2*pi*k/96)) for k in range(96)]
        optic=patch(label+' '+str(side),border,mt,'Lights',rings=12)
        for vertex in optic.data.vertices:
            vertex.co=rear_surface(vertex.co.y,vertex.co.z)
        optic.data.update()
        curve(label+' optical ring '+str(side),[rear_surface(side*y+r*.83*cos(2*pi*k/96),z+r*.83*sin(2*pi*k/96),.017) for k in range(96)],.00075,mt,'Lights',True)

for side in [-1,1]:
    obj=bpy.data.objects['Rear head restraint '+str(side)]
    obj.location.x=1.205;obj.location.z=.948

# A thin stamped roof edge and laminated glass avoid an exaggerated raised lip.
roof=bpy.data.objects['Double-curved roof panel']
roof.modifiers['Roof panel thickness'].thickness=.003
for name in ['Front windshield','Rear heated glass']:
    bpy.data.objects[name].modifiers['Laminated glass'].thickness=.0024
    bpy.data.objects[name+' bonded black perimeter'].data.bevel_depth=.0055

# Move the orthographic camera back so its entire frame begins above the ground.
sidecam=bpy.data.objects['Camera - Side elevation']
sidecam.location=(0,-40,2.70);aim(sidecam,(0,0,.70))
sidecam.data.clip_end=350
bpy.context.scene.camera=bpy.data.objects['Camera - Front three quarter']
bpy.context.scene.render.resolution_x=1800;bpy.context.scene.render.resolution_y=1150
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe.blend'))
result={'stage':'final surface fit','projection_misses':len(misses),'objects':len(bpy.context.scene.objects)}
