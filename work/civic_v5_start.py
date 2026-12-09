from pathlib import Path
exec(Path(r'work/civic_v5_common.py').read_text(),globals())
source=bpy.data.filepath
bpy.context.window.scene=bpy.data.scenes['Civic - Exterior']
camera('Camera - Headlight detail',(-3.9,-2.9,1.44),(-1.995,-.60,.733),ortho=.85)
camera('Camera - Mirror detail',(.32,-2.52,1.35),(-.755,-.866,1.014),ortho=.58)
camera('Camera - Mirror front',(-1.90,-2.30,1.31),(-.755,-.866,1.014),ortho=.60)
camera('Camera - Headlight front',(-4.5,-.57,.78),(-2.06,-.57,.736),ortho=.67)
save()
items=[]
for obj in bpy.context.scene.objects:
    if any(s in obj.name.lower() for s in ['mirror','headlight','halogen','high beam','amber']):
        bb=[obj.matrix_world@Vector(v) for v in obj.bound_box]
        items.append({'name':obj.name,'type':obj.type,'bounds':{'min':[min(p[i] for p in bb) for i in range(3)],'max':[max(p[i] for p in bb) for i in range(3)]},'modifiers':[m.type for m in obj.modifiers]})
Path(r'work/civic-v5-original-parts.json').write_text(json.dumps(items,indent=2))
result={'source':source,'saved':bpy.data.filepath,'parts':[x['name'] for x in items]}
