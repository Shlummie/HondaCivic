import bpy,json
from mathutils import Vector
from pathlib import Path
root=bpy.data.objects.get('Civic 2004 EX - Vehicle')
assert root,'Expected Civic model is not open'
matches=[]
for o in root.children_recursive:
    if any(s in o.name.lower() for s in ['grill','front honda','mirror','badge']):
        points=[o.matrix_world@Vector(p) for p in o.bound_box]
        entry={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'matrix':[list(row) for row in o.matrix_world],'bounds':{'min':[min(p[i] for p in points) for i in range(3)],'max':[max(p[i] for p in points) for i in range(3)]},'materials':[m.name for m in getattr(o.data,'materials',[])],'modifiers':[{'name':m.name,'type':m.type} for m in o.modifiers]}
        if o.type=='MESH':entry.update(vertices=len(o.data.vertices),faces=len(o.data.polygons))
        elif o.type=='CURVE':entry.update(splines=len(o.data.splines),points=sum(len(s.points) for s in o.data.splines),bevel_depth=o.data.bevel_depth)
        matches.append(entry)
result={'file':bpy.data.filepath,'is_dirty':bpy.data.is_dirty,'scene':bpy.context.scene.name,'camera':bpy.context.scene.camera.name if bpy.context.scene.camera else None,'matches':matches,'root_revision':root.get('revision'),'cameras':[o.name for o in bpy.data.objects if o.type=='CAMERA']}
Path(r'work/civic-v7-inspection.json').write_text(json.dumps(result,indent=2))
