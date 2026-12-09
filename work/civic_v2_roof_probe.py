import bpy,bmesh
from mathutils import Vector
obj=bpy.data.objects['Continuous roof and A B C pillar shell']
ref=bpy.data.objects['Reference roof envelope']
bm=bmesh.new();bm.from_mesh(obj.data)
edges=sum(not e.is_manifold for e in bm.edges);bm.free()
points=[]
for x in [-.34,-.23,-.16,-.10,.0,.25,.5,.58,.66]:
    for y in [0,.45,.56,.62]:
        a=ref.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
        b=obj.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
        points.append({'x':x,'y':y,'reference':a[0],'roof':b[0],'ref_z':a[1].z if a[0] else None,'roof_z':b[1].z if b[0] else None})
result={'vertices':len(obj.data.vertices),'faces':len(obj.data.polygons),'nonmanifold_edges':edges,'materials':[m.name for m in obj.data.materials],'points':points}
