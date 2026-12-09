import bpy,json,bmesh
from pathlib import Path
previous_file=bpy.data.filepath
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
bpy.context.window.scene=bpy.data.scenes['Civic - Exterior']
parts=['Formed body shell','Continuous roof and A B C pillar shell','Rear quarter and bumper formed skin','Rear deck and trunk crown','Headlamp aperture correction skin -1','Headlamp aperture correction skin 1','Reference roof envelope','Reference body surface']
bpy.data.libraries.write(r'work/civic-v6-body-source.blend',{bpy.data.objects[n] for n in parts},fake_user=True,compress=True)
records=[]
for name in parts:
    obj=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(obj.data)
    records.append({'name':name,'vertices':len(bm.verts),'faces':len(bm.faces),'boundary_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'bounds':[[min(v.co[i] for v in bm.verts),max(v.co[i] for v in bm.verts)] for i in range(3)],'modifiers':[(m.name,m.type) for m in obj.modifiers]})
    bm.free()
camera('Camera - Body C pillar',(3.05,-2.40,2.12),(1.23,-.64,1.11),ortho=1.03)
camera('Camera - Body C pillar opposite',(3.05,2.40,2.12),(1.23,.64,1.11),ortho=1.03)
camera('Camera - Body cowl',(-2.22,-2.0,1.83),(-.86,-.64,.99),ortho=.87)
save()
Path(r'work/civic-v6-source-info.json').write_text(json.dumps(records,indent=2))
result={'previous_file':previous_file,'saved':bpy.data.filepath,'parts':records}
