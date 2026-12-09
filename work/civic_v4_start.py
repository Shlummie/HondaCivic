from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
source=bpy.data.filepath
root['revision']='Window pillar, rear body and underbody revision 4 in progress'
camera('Camera - Window joint',(.52,-3.0,1.27),(.52,-.70,1.15),ortho=.77)
camera('Camera - Underbody',(-3.6,-4.2,-4.5),(0,0,.3),ortho=5.7)
camera('Camera - Rear detail',(5.8,-4.3,2.05),(1.25,0,.75),lens=65)
camera('Camera - Underside plan',(0,0,-7),(0,0,.2),ortho=5.3)
bpy.context.scene.render.resolution_percentage=100
save()
report=[]
for obj in bpy.data.objects:
    if any(c.name in ['Civic.Underbody','Civic.Trim','Civic.Lights'] for c in obj.users_collection):
        if obj.type in ['MESH','CURVE','FONT']:
            vs=[obj.matrix_world@Vector(p) for p in obj.bound_box]
            report.append({'name':obj.name,'min':[min(p[i] for p in vs) for i in range(3)],'max':[max(p[i] for p in vs) for i in range(3)]})
Path(r'work/civic-v4-parts.json').write_text(json.dumps(report,indent=2))
result={'source':source,'saved':bpy.data.filepath,'underbody':[x for x in report if x['name'] in [o.name for o in collection('Underbody').objects]]}
