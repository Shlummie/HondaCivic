import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
records=[]
for o in scene.objects:
    if o.hide_render or o.type not in {'MESH','CURVE','FONT'}:continue
    if not any(c.name in {'Civic.Body','Civic.Glazing','Civic.Trim','Civic.Interior','Civic.Lights','Civic.Underbody'} for c in o.users_collection):continue
    ev=o.evaluated_get(dg);me=ev.to_mesh()
    vv=[o.matrix_world@v.co for v in me.vertices]
    rec={'name':o.name,'bounds':[[min(v[i] for v in vv) for i in range(3)],[max(v[i] for v in vv) for i in range(3)]],'vertices':len(vv),'modifiers':[m.type for m in o.modifiers]}
    records.append(rec);ev.to_mesh_clear()
Path(r'work/civic-red-inspection.json').write_text(json.dumps(records,indent=2))
result={'scene':scene.name,'filepath':bpy.data.filepath,'inspected_objects':len(records),'sunroof_objects':[o.name for o in scene.objects if 'sunroof' in o.name.lower() or 'moonroof' in o.name.lower()],'saved_report':'work/civic-red-inspection.json'}
