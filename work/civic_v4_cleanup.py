from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
body=bpy.data.objects['Formed body shell'];bm=bmesh.new();bm.from_mesh(body.data)
old_walls=[]
for f in bm.faces:
    p=f.calc_center_median()
    if p.z<.655 and ((-1.94<p.x<-1.0 and abs(p.y)<.665) or (.855<p.x<1.58 and abs(p.y)<.60)):
        old_walls.append(f)
bmesh.ops.delete(bm,geom=old_walls,context='FACES');bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(body.data);bm.free()
# Trim the original floor's rear edge so it cannot cover the formed replacement floorpan.
floor=bpy.data.objects['Interior floor']
floor['part_note']='Cabin carpet above the structural floorpan'
for side in [-1,1]:
    line=bpy.data.objects['Long coupe door shut line '+str(side)]
    for spl in line.data.splines:
        for p in spl.points:
            if p.co.x>.40 and p.co.z>.55:
                p.co.x+=.046*max(0,min(1,(p.co.z-.55)/.426))
                p.co=(*face_project(p.co[:3],'side',.0005),1)
# Reposition the inline exhaust flanges onto the routed centre pipe.
for name,loc in [('Exhaust joint flange 0',(-.73,.043,.230)),('Exhaust joint flange 1',(.075,-.027,.230)),('Exhaust joint flange 2',(1.385,-.443,.246))]:
    bpy.data.objects[name].location=loc
# The optical bowls need diffuse red response as well as the prismatic highlights.
for name in ['Tail reflector red','Tail optical red']:
    bs=material(name).node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.16
    bs.inputs['Roughness'].default_value=.24
for o in collection('Lights').objects:
    if o.name.startswith(('Tail lamp red outer','Clear reverse lens cover')):o.visible_shadow=False
scene=bpy.context.scene;scene['inspect_underbody']=False
exec(Path(r'work/civic_v4_view_setup.py').read_text(),globals())
save()
result={'removed_original_inner_blocking_faces':len(old_walls),'saved':bpy.data.filepath}
