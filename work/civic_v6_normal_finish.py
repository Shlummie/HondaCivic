from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
o=bpy.data.objects['Continuous exterior body shell'];m=o.data;m.calc_loop_triangles()
vs=[v.co.copy() for v in m.vertices];normals={loop.vertex_index:m.corner_normals[loop.index].vector.copy() for loop in m.loops}
tree=BVHTree.FromPolygons(vs,[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
def side_y(x,z,side):
    p,n,i,d=tree.ray_cast(Vector((x,side*2,z)),Vector((0,-side,0)),2)
    return abs(p.y) if p is not None and side*p.y>.7 else None
def smoothstep(t):t=max(0,min(1,t));return t*t*(3-2*t)
changed=0;result_normals=[]
for i,p in enumerate(vs):
    n=normals[i]
    if 1.415<p.x<1.895 and abs(p.y)>.76 and .205<p.z<1.0:
        side=1 if p.y>0 else -1;h=.011
        xa=side_y(p.x-h,p.z,side);xb=side_y(p.x+h,p.z,side);za=side_y(p.x,p.z-h,side);zb=side_y(p.x,p.z+h,side)
        if all(v is not None for v in [xa,xb,za,zb]):
            fresh=Vector((-(xb-xa)/(2*h),side,-(zb-za)/(2*h))).normalized()
            w=smoothstep((p.x-1.415)/.055)*smoothstep((1.895-p.x)/.055)*smoothstep((abs(p.y)-.76)/.04)*smoothstep((p.z-.205)/.045)
            n=n.lerp(fresh,w).normalized();changed+=1
    result_normals.append(tuple(n))
m.normals_split_custom_set_from_vertices(result_normals)
save();result={'surface_normals_blended':changed,'vertex_positions_changed':False}
