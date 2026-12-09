from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
roof_code=Path(r'work/civic_v2_roof_repair.py').read_text()
roof_code=roof_code.replace('civic_v2_common.py','civic_red_common.py').replace(", 'Moonroof seal'",'').replace(",'Moonroof seal'",'')
exec(roof_code,globals())
removed=[]
for obj in list(bpy.data.objects):
    if 'moonroof' in obj.name.lower() or 'sunroof' in obj.name.lower():
        removed.append(obj.name)
        bpy.data.objects.remove(obj,do_unlink=True)

# Keep the new continuous roof outside the two bonded glass apertures.
holes=[]
for name in ['Front windshield bonded black perimeter','Rear heated glass bonded black perimeter']:
    holes.append([(p.co.x,p.co.y) for p in bpy.data.objects[name].data.splines[0].points])
roof=bpy.data.objects['Continuous roof and A B C pillar shell']
bm=bmesh.new();bm.from_mesh(roof.data)
trim=[f for f in bm.faces if f.calc_area()<3e-9 or any(inside((f.calc_center_median().x,f.calc_center_median().y),poly) for poly in holes)]
bmesh.ops.delete(bm,geom=trim,context='FACES')
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(roof.data);bm.free()

mat('Paint',(.46,.007,.012),.025,.245,coat=.50)
paint_bs=material('Paint').node_tree.nodes.get('Principled BSDF')
paint_bs.inputs['Coat Roughness'].default_value=.15
mat('Headliner',(.20,.20,.19),0,.85)

# Recessed headlining below the steel crown; it cannot share the exterior surface.
old=bpy.data.objects.get('Closed roof interior headlining')
if old:bpy.data.objects.remove(old,do_unlink=True)
head_xy=[(-.170,-.465),(-.145,-.505),(.515,-.505),(.583,-.455),(.583,.455),(.515,.505),(-.145,.505),(-.170,.465)]
outline=smooth_points([(x,y,0) for x,y in head_xy],10,True)
lining=patch('Closed roof interior headlining',[roof_project(x,y,-.018) for x,y,z in outline],'Headliner','Interior',rings=28)
for v in lining.data.vertices:v.co=roof_project(v.co.x,v.co.y,-.018)
lining.data.update()
sol=lining.modifiers.new('Headliner thickness','SOLIDIFY');sol.thickness=.003;sol.offset=-1

root=bpy.data.objects['Civic 2004 EX - Vehicle']
root['revision']='Red paint and solid roof, detail cleanup revision 3'
root['configuration']='2004 Civic coupe; custom red paint, no sunroof, factory-style 15-inch wheels'
root['modeling_note']='Full-scale photo-based reconstruction. Custom solid-roof configuration. Exterior details inspected in rendered views; cabin and underbody simplified.'
scene=bpy.context.scene
scene.camera=bpy.data.objects['Camera - Front three quarter']
scene.cycles.samples=64
save()
result={'removed_sunroof_objects':removed,'roof_faces':len(roof.data.polygons),'removed_glass_overlap_slivers':len(trim),'paint':'gloss red','saved':bpy.data.filepath}
