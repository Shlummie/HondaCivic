import bpy,json
from pathlib import Path
o=bpy.data.objects['LOD0 - Interior'];m=o.data
adj={i:[] for i in range(len(m.vertices))}
for e in m.edges:
    a,b=e.vertices;adj[a].append(b);adj[b].append(a)
todo=[m.polygons[1760].vertices[0]];seen=set(todo)
while todo:
    v=todo.pop()
    for w in adj[v]:
        if w not in seen:seen.add(w);todo.append(w)
verts=[o.matrix_world@m.vertices[i].co for i in seen]
glass=[]
for level in [0,1,2]:
    g=bpy.data.objects['LOD'+str(level)+' - Windows'];g.data.calc_loop_triangles()
    glass.append({'level':level,'tris':len(g.data.loop_triangles),'faces':len(g.data.polygons)})
result={'component_vertices':len(seen),'component_bounds_min':[min(v[i] for v in verts) for i in range(3)],'component_bounds_max':[max(v[i] for v in verts) for i in range(3)],'vertex_ids':sorted(seen),'parts':list(o['source_parts']),'glass':glass}
(Path(r'work')/'civic-optimize-interior-probe.json').write_text(json.dumps(result,indent=2))
