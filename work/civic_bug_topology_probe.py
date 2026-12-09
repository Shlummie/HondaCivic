import bpy,bmesh,json
from pathlib import Path
WORK=Path(r'work')
rows=[]
for name in ['LOD0 - Exterior details','LOD0 - Lamp lenses - no shadow']:
    o=bpy.data.objects[name];m=o.data;bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
    seen=set()
    for edge in bm.edges:
        if len(edge.link_faces)<=2 or edge.verts[0].index in seen:continue
        group={edge.verts[0]};todo=list(group);seen.add(edge.verts[0].index)
        while todo:
            v=todo.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w.index not in seen:seen.add(w.index);group.add(w);todo.append(w)
        fs={f for v in group for f in v.link_faces};es={e for v in group for e in v.link_edges};uv=m.uv_layers['MaterialPaletteUV']
        tiles=sorted({tuple(int(k*8) for k in uv.data[m.polygons[f.index].loop_start].uv) for f in fs})
        rows.append({'object':name,'vertices':len(group),'faces':len(fs),'nonmanifold_edges':sum(len(e.link_faces)>2 for e in es),'bounds_min':[min(v.co[k] for v in group) for k in range(3)],'bounds_max':[max(v.co[k] for v in group) for k in range(3)],'palette_tiles':tiles,'bad_edges':[{'edge':e.index,'points':[list(v.co) for v in e.verts],'faces':[{'id':f.index,'normal':list(f.normal),'area':f.calc_area(),'center':list(f.calc_center_median())} for f in e.link_faces]} for e in es if len(e.link_faces)>2]})
    bm.free()
(WORK/'civic-bug-topology-probe.json').write_text(json.dumps(rows,indent=2))
result={'components':[{k:v for k,v in r.items() if k!='bad_edges'} for r in rows]}
