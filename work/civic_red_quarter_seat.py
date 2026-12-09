from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
dg=bpy.context.evaluated_depsgraph_get()
roof=bpy.data.objects['Continuous roof and A B C pillar shell']
source=bpy.data.meshes.new_from_object(roof.evaluated_get(dg),depsgraph=dg)
bm=bmesh.new();bm.from_mesh(source);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for v in bm.verts:v.co+=v.normal*.0008
bm.to_mesh(source);bm.free()
fitted=[]
for side in [-1,1]:
    obj=bpy.data.objects['Coupe rear quarter glass '+str(side)]
    backup=obj.data.copy();before=len(obj.data.vertices)
    cutter=bpy.data.objects.new('Temporary quarter-window roof clearance',source.copy())
    collection('Construction').objects.link(cutter)
    boolean_difference(obj,cutter)
    if len(obj.data.vertices)<before*.75:
        obj.data=backup
        raise RuntimeError('Quarter glass fitting removed too much geometry; source retained')
    if backup.users==0:bpy.data.meshes.remove(backup)
    fitted.append({'side':side,'vertices_before':before,'vertices_after':len(obj.data.vertices)})
if source.users==0:bpy.data.meshes.remove(source)
save()
result={'quarter_glass_fitted_to_sheet_metal':fitted,'minimum_cutter_offset_mm':.8}
