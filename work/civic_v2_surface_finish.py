from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
root=bpy.data.objects['Civic 2004 EX - Vehicle']
def delta(x):return interp([(-1.1,-.034),(-.970,-.034),(-.86,-.021),(-.72,-.005),(-.64,0),(2,0)],x)
if not root.get('cowl_fit_v2_done'):
    targets=list(collection('Glazing').objects)+[bpy.data.objects['Reference roof envelope']]
    targets += [o for o in collection('Trim').objects if o.name.startswith(('Parked wiper','Mirror sail panel'))]
    for obj in targets:
        if obj.type=='MESH':
            for v in obj.data.vertices:v.co.z+=delta(v.co.x)
            obj.data.update()
        elif obj.type=='CURVE':
            for spline in obj.data.splines:
                for p in spline.points:p.co.z+=delta(p.co.x)
    root['cowl_fit_v2_done']=True
for obj in collection('Lights').objects:
    if obj.name.startswith('Headlight inner black housing'):
        obj.data.materials.clear();obj.data.materials.append(material('Alloy recess'))
for obj in collection('Wheels').objects:
    if obj.name.startswith('OEM curved five-spoke casting'):
        # Face normals must point away from the car before giving the casting its thickness.
        side=-1 if obj.name.endswith('L') else 1
        bm=bmesh.new();bm.from_mesh(obj.data)
        if sum(f.normal.y for f in bm.faces)*side<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data);bm.free()
mat('Paint',(.33,.35,.37),.63,.26,coat=.4)
material('Window glass').node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.58,.73,.76,1)
bpy.context.scene.view_settings.exposure=-.7
save()
result={'stage':'cowl and material finish'}
