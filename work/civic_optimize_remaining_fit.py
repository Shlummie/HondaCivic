import bpy,json,math
from pathlib import Path
from mathutils import Vector
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
work=OUT.parent.parent/'work'
profile={o['name']:o for o in json.loads((work/'civic-optimize-inspection.json').read_text())['objects']}
palette=json.loads((OUT/'MATERIAL_PALETTE.json').read_text())['entries']
rubber={i for i,p in enumerate(palette) if p['material'] in ['Civic / Rubber','Civic / Tread grooves']}
assert rubber,[(i,p['material']) for i,p in enumerate(palette)]
changes=[]
for level in [0,1,2]:
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)]
    if level>0:
        o=bpy.data.objects['LOD'+str(level)+' - Windows'];o.data=bpy.data.objects['LOD0 - Windows'].data.copy()
        o['glass_quality']='Retains LOD0 glazing to prevent refraction artifacts on thin paired surfaces.'
    o=bpy.data.objects['LOD'+str(level)+' - Interior'];m=o.data
    adj={i:[] for i in range(len(m.vertices))}
    for e in m.edges:
        a,b=e.vertices;adj[a].append(b);adj[b].append(a)
    remaining=set(adj);fixed=[]
    while remaining:
        first=remaining.pop();seen={first};todo=[first]
        while todo:
            v=todo.pop()
            for w in adj[v]:
                if w not in seen:seen.add(w);remaining.discard(w);todo.append(w)
        vs=[o.matrix_world@m.vertices[i].co for i in seen]
        lo=Vector(tuple(min(p[i] for p in vs) for i in range(3)));hi=Vector(tuple(max(p[i] for p in vs) for i in range(3)))
        if 1.19<lo.x<1.24 and 1.52<hi.x<1.58 and hi.y-lo.y>1.15 and hi.z>1.07:
            original=profile['Rear parcel shelf'];zlo=original['bounds_min'][2];zhi=original['bounds_max'][2]
            inv=o.matrix_world.inverted()
            for i in seen:
                p=o.matrix_world@m.vertices[i].co;p.z=zlo+(p.z-lo.z)/(hi.z-lo.z)*(zhi-zlo);m.vertices[i].co=inv@p
            fixed.extend(seen)
    if fixed:
        normals=[n.vector.copy() for n in m.corner_normals]
        for f in m.polygons:
            if any(v in fixed for v in f.vertices):
                for li in f.loop_indices:normals[li]=Vector((0,0,0))
        m.normals_split_custom_set(normals);m.update()
    clamps=0
    for o in root.children_recursive:
        if o.type!='MESH' or not o.parent or o.parent.type!='EMPTY' or 'Wheel' not in o.parent.name:continue
        m=o.data;uv=m.uv_layers['MaterialPaletteUV'];tireverts=set()
        for f in m.polygons:
            coord=uv.data[f.loop_start].uv;idx=int(coord.y*8)*8+int(coord.x*8)
            if idx in rubber:tireverts.update(f.vertices)
        # Source tread radius is 0.3089 m; retain a 0.6 mm tolerance.
        for i in tireverts:
            v=m.vertices[i];radius=math.hypot(v.co.x,v.co.z)
            if radius>.3095:v.co.x*=.3095/radius;v.co.z*=.3095/radius;clamps+=1
        m.update()
    changes.append({'level':level,'parcel_shelf_vertices_restored':len(fixed),'tire_spike_vertices_limited':clamps})
for level,cam,file,width,height in [(0,'Camera - Rear three quarter','Civic_Optimized_Rear.png',1600,1022),(2,'Camera - Front three quarter','Civic_Optimized_LOD2.png',800,511)]:
    s=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=s;s.camera=bpy.data.objects[cam];s.render.resolution_x=width;s.render.resolution_y=height;s.render.filepath=str(OUT/file);bpy.ops.render.render(write_still=True)
bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD0']
(work/'civic-optimize-final-fit-corrections.json').write_text(json.dumps(changes,indent=2))
result={'fit_corrections':changes}
