from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
def inside(pt,poly):
    x,y=pt;c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
holes=[]
for name in ['Front windshield bonded black perimeter','Rear heated glass bonded black perimeter','Moonroof seal']:
    holes.append([(p.co.x,p.co.y) for p in bpy.data.objects[name].data.splines[0].points])
roof=bpy.data.objects['Continuous roof and A B C pillar shell']
bm=bmesh.new();bm.from_mesh(roof.data)
remove=[]
for f in bm.faces:
    c=f.calc_center_median()
    if f.calc_area()<.000000003 or any(inside((c.x,c.y),poly) for poly in holes):remove.append(f)
bmesh.ops.delete(bm,geom=remove,context='FACES')
bm.to_mesh(roof.data);bm.free()
for obj in collection('Lights').objects:
    if obj.type=='MESH' and obj.name.startswith(('Upper stop reflector','Lower signal reflector')):
        for v in obj.data.vertices:v.co=face_project(v.co,'rear',.009)
        obj.data.update()
    elif obj.type=='CURVE' and obj.name.startswith(('Upper stop reflector','Lower signal reflector')):
        for spline in obj.data.splines:
            for p in spline.points:p.co=(*face_project(p.co[:3],'rear',.0095),1)
mat('Red lens',(.22,.0018,.0035),.05,.09,.42,.25)
mat('Red optic',(.12,.001,.002),.70,.16)
# A neutral photographic glass treatment preserves Fresnel reflections and cabin visibility.
glass=material('Window glass');bs=glass.node_tree.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value=.038
bs.inputs['Base Color'].default_value=(.60,.74,.77,1)
bs.inputs['IOR'].default_value=1.46
for light in collection('Studio').objects:
    if light.type=='LIGHT':light.visible_glossy=False
scene=bpy.context.scene
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.40
scene.cycles.samples=96
scene.camera=bpy.data.objects['Camera - Front three quarter']
save()
result={'removed_roof_slivers':len(remove),'roof_faces':len(roof.data.polygons),'stage':'final glass and rear optics'}
