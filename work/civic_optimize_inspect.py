import bpy,json,math
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
work=Path(r'work')
root=bpy.data.objects['Civic 2004 EX - Vehicle']
dg=bpy.context.evaluated_depsgraph_get();items=[];totals=defaultdict(int);materials={}
for o in root.children_recursive:
    if o.hide_render or o.type not in {'MESH','CURVE','FONT'}:continue
    e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles()
    points=[o.matrix_world@Vector(p) for p in o.bound_box]
    entry={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'collections':[c.name for c in o.users_collection],'base_faces':len(o.data.polygons) if o.type=='MESH' else None,'vertices':len(m.vertices),'triangles':len(m.loop_triangles),'materials':[m.name for m in m.materials if m],'modifiers':[{'name':d.name,'type':d.type,'levels':getattr(d,'levels',None),'segments':getattr(d,'segments',None)} for d in o.modifiers],'bounds_min':[min(p[i] for p in points) for i in range(3)],'bounds_max':[max(p[i] for p in points) for i in range(3)]}
    if o.type in {'CURVE','FONT'}:entry.update(bevel_resolution=o.data.bevel_resolution,resolution_u=o.data.resolution_u,bevel_depth=o.data.bevel_depth)
    items.append(entry)
    for c in o.users_collection:totals[c.name]+=entry['triangles']
    for mt in m.materials:
        if not mt or mt.name in materials:continue
        bs=mt.node_tree.nodes.get('Principled BSDF') if mt.use_nodes else None
        materials[mt.name]={'users':mt.users,'diffuse_color':list(mt.diffuse_color),'inputs':{k: list(bs.inputs[k].default_value) if k=='Base Color' else bs.inputs[k].default_value for k in ['Base Color','Metallic','Roughness','Transmission Weight','Alpha']} if bs else {}}
    e.to_mesh_clear()
items.sort(key=lambda x:-x['triangles'])
payload={'file':bpy.data.filepath,'is_dirty':bpy.data.is_dirty,'scene':bpy.context.scene.name,'revision':root.get('revision'),'total_triangles':sum(o['triangles'] for o in items),'collections':dict(totals),'objects':items,'materials':materials}
(work/'civic-optimize-inspection.json').write_text(json.dumps(payload,indent=2))
result={k:payload[k] for k in ['file','is_dirty','scene','revision','total_triangles','collections']}
result.update(top_objects=[{k:o[k] for k in ['name','triangles','base_faces','modifiers']} for o in items[:32]],mesh_count=len(items),material_count=len(materials))
