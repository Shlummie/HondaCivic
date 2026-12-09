import bpy,json
from mathutils import Vector
from pathlib import Path
data={}
for name in ['Formed body shell','Rear quarter and bumper formed skin','Rear deck and trunk crown','Continuous roof and A B C pillar shell']:
    o=bpy.data.objects[name];data[name]={'matrix':[list(row) for row in o.matrix_world],'modifiers':[m.type for m in o.modifiers]}
    if name!='Continuous roof and A B C pillar shell':
        data[name]['join_vertices']=[list(v.co) for v in o.data.vertices if abs(v.co.x-1.595)<.00005 and v.co.y<0]
body=bpy.data.objects['Formed body shell']
data['body_bottom_patch']=[{'center':list(p.center),'normal':list(p.normal),'area':p.area,'verts':[list(body.data.vertices[i].co) for i in p.vertices]} for p in body.data.polygons if p.center.z<.50 and abs(p.center.y)<.7 and -.05>p.normal.z and p.center.x<-.9]
Path(r'work/civic-v4-join-probe.json').write_text(json.dumps(data,indent=2))
result={'parts':{k:{'matrix':v['matrix'],'modifiers':v['modifiers'],'join_count':len(v.get('join_vertices',[]))} for k,v in data.items() if isinstance(v,dict)},'bottom_patch_count':len(data['body_bottom_patch'])}
