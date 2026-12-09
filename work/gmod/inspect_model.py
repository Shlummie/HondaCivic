import bpy, json
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
out = {'scenes': [], 'materials': [], 'images': []}
for scene in bpy.data.scenes:
    row = {'name': scene.name, 'objects': []}
    for ob in scene.objects:
        if ob.type not in {'MESH', 'EMPTY'}: continue
        bounds = [ob.matrix_world @ Vector(v) for v in ob.bound_box] if ob.type == 'MESH' else []
        row['objects'].append({'name':ob.name, 'type':ob.type, 'parent':ob.parent.name if ob.parent else None,
          'location':list(ob.matrix_world.translation), 'vertices':len(ob.data.vertices) if ob.type=='MESH' else 0,
          'materials':[m.name for m in ob.data.materials] if ob.type=='MESH' else [],
          'uvs':[u.name for u in ob.data.uv_layers] if ob.type=='MESH' else [],
          'min':[min(v[i] for v in bounds) for i in range(3)] if bounds else None,
          'max':[max(v[i] for v in bounds) for i in range(3)] if bounds else None})
    out['scenes'].append(row)
for mat in bpy.data.materials:
    if not mat.users: continue
    row={'name':mat.name, 'nodes':[], 'links':[]}
    if mat.use_nodes:
        for n in mat.node_tree.nodes:
            row['nodes'].append({'name':n.name,'type':n.type,'image':n.image.name if n.type=='TEX_IMAGE' and n.image else None,
                'uv_map':n.uv_map if n.type=='UVMAP' else None,
                'inputs':{i.name:list(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value for i in n.inputs if hasattr(i,'default_value') and not i.is_linked and isinstance(i.default_value,(int,float))}})
        row['links']=[[l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name] for l in mat.node_tree.links]
    out['materials'].append(row)
for im in bpy.data.images:
    out['images'].append({'name':im.name,'size':list(im.size),'filepath':im.filepath})
(root/'work/gmod/model-inspection.json').write_text(json.dumps(out,indent=2))
print('INSPECTION_WRITTEN', [(s['name'],len(s['objects'])) for s in out['scenes']])
