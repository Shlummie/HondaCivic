import bpy,math,json
from pathlib import Path
from mathutils import Vector
work=Path(r'work')
stats=[]
for level in [0,1,2]:
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)];wheel_clamps=0;normal_groups=0
    for o in root.children_recursive:
        if o.type!='MESH':continue
        m=o.data
        uv=m.uv_layers['MaterialPaletteUV']
        for f in m.polygons:
            old=uv.data[f.loop_start].uv;tx=min(7,max(0,int(old.x*8)));ty=min(7,max(0,int(old.y*8)))
            for li in f.loop_indices:
                p=o.matrix_world@m.vertices[m.loops[li].vertex_index].co
                uv.data[li].uv=((tx+.5+.12*p.x/2.5+.04*p.z/1.5)/8,(ty+.5+.12*p.y/1.1+.025*p.z/1.5)/8)
        normals=[n.vector.copy() for n in m.corner_normals];byvert={}
        for f in m.polygons:
            if not f.use_smooth:continue
            for li in f.loop_indices:byvert.setdefault(m.loops[li].vertex_index,[]).append(li)
        threshold=math.cos(math.radians(2))
        for indices in byvert.values():
            groups=[]
            for li in indices:
                group=next((g for g in groups if normals[g[0]].dot(normals[li])>threshold),None)
                if group is None:groups.append([li])
                else:group.append(li)
            for g in groups:
                n=sum((normals[i] for i in g),Vector()).normalized()
                for i in g:normals[i]=n.copy()
            normal_groups+=len(groups)
        m.normals_split_custom_set(normals)
    stats.append({'level':level,'wheel_vertices_clamped_to_original_radius':wheel_clamps,'smooth_normal_groups':normal_groups})
result={'levels':stats}
(work/'civic-optimize-stream-report.json').write_text(json.dumps(stats,indent=2))
