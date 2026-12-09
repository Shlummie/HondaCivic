from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())
ref=bpy.data.objects['Reference body surface']

mat('Grille matte',(.004,.005,.006),0,.78)
material('Grille matte').node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.20
for obj in bpy.context.scene.objects:
    if any(obj.name.startswith(p) for p in ['Black upper grille','Upper grille satin edge','Upper grille lattice','Deep lower bumper intake','Lower intake louver']):
        obj.data.materials.clear();obj.data.materials.append(material('Grille matte'))
    if obj.name.startswith('Lower intake louver'):
        obj.data.bevel_depth=.0035

prefixes=['Rear red reflector backing','Triangular rear red lens','Tail lamp black gasket','Coupe tail lamp side wrap','Tail lamp side wrap gasket','Brake light','Clear reverse light','Tail lens internal fluting','Wiper arm','Wiper blade']
for obj in list(bpy.context.scene.objects):
    if any(obj.name.startswith(p) for p in prefixes):bpy.data.objects.remove(obj,do_unlink=True)

def rear_project(co,offset=.004):
    co=Vector(co);centre=Vector((1.10,0,co.z));radial=co-centre;radial.z=0;radial.normalize()
    ok,p,n,i=ref.ray_cast(centre+radial*4,-radial)
    return tuple(p+radial*offset) if ok else tuple(co)

def rear_surface(y,z):
    ok,p,n,i=ref.ray_cast(Vector((4,y,z)),Vector((-1,0,0)))
    return (p.x+.010,y,z) if ok else (rear_x(y,z)+.010,y,z)

for side in [-1,1]:
    outline=[(2.17,side*.445,.887),(2.10,side*.610,.866),(1.96,side*.804,.806),(1.661,side*.848,.682),(1.907,side*.831,.658),(2.170,side*.458,.665)]
    # A single continuous lens wraps around the rear corner, avoiding separate floating patches.
    boundary=[rear_project(p) for p in smooth_points(outline,8,True)]
    lens=patch('Unified triangular coupe tail lamp '+str(side),boundary,'Red lens','Lights',rings=12)
    for vertex in lens.data.vertices:vertex.co=rear_project(vertex.co,.004)
    lens.data.update()
    curve('Unified tail lamp perimeter seal '+str(side),boundary,.0026,'Panel gaps','Lights',True)
    for label,yy,z,r,mt in [('Red brake optic',.558,.818,.047,'Red lens'),('Clear reverse optic',.514,.724,.034,'Lens white')]:
        loc=rear_surface(side*yy,z)
        cylinder(label+' housing '+str(side),loc,r+.003,.003,'Red lens' if mt=='Red lens' else 'Chrome','Lights',axis=(1,0,0),vertices=64)
        loc=(loc[0]+.002,loc[1],loc[2])
        cylinder(label+' lens '+str(side),loc,r,.002,mt,'Lights',axis=(1,0,0),vertices=64)
        curve(label+' inner optics '+str(side),[(loc[0]+.002,loc[1]+r*.82*cos(a),loc[2]+r*.82*sin(a)) for a in [2*pi*k/80 for k in range(80)]],.0008,mt,'Lights',True)
    paths=[]
    for z in [.687+i*.011 for i in range(8)]:
        for lo,hi in [(.602,.688)]:
            paths.append([rear_surface(side*y,z) for y in [lerp(lo,hi,i/18) for i in range(19)]])
    multi_curve('Subtle red lens ribbing '+str(side),paths,.00055,'Red lens','Lights')

def windshield(u,t):
    return (-.94+.69*t-.027*(1-u*u)*sin(pi*t)-.004,u*lerp(.728,.604,t),lerp(.884,1.322,t)+lerp(.027,.035,t)*(1-u*u)+.003)
for side in [-1,1]:
    t=.09 if side<0 else .055
    arm=[windshield(side*.16,.017),windshield(side*.32,t*.74),windshield(side*.48,t)]
    curve('Parked windshield wiper arm '+str(side),smooth_points(arm,10),.0032,'Black trim','Trim')
    blade=[windshield(side*lerp(.11,.87,i/64),t+.006*sin(pi*i/64)) for i in range(65)]
    curve('Parked windshield wiper blade '+str(side),blade,.0045,'Black trim','Trim')

# Reduce overly bright glass reflection from the front-facing studio card.
bpy.data.lights['Studio front fascia fill'].energy=420
bpy.data.lights['Studio key softbox'].energy=1500
bpy.data.lights['Studio roof strip'].energy=1300
bpy.context.scene.cycles.samples=128
bpy.context.scene.render.resolution_x=1800;bpy.context.scene.render.resolution_y=1150
bpy.context.scene.camera=bpy.data.objects['Camera - Front three quarter']
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe.blend'))
result={'stage':'finished exterior detail','objects':len(bpy.context.scene.objects),'samples':128}
