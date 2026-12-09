import bpy,json
from mathutils import Vector
out=[]
for o in bpy.data.objects['Civic 2004 EX - Vehicle'].children_recursive:
    if o.type!='CURVE':continue
    pts=[o.matrix_world@Vector(p.co[:3]) for s in o.data.splines for p in s.points]
    near=[tuple(p) for p in pts if -1.02<p.x<-.68 and -.84<p.y<-.69 and .87<p.z<.985]
    if near:out.append({'name':o.name,'radius':o.data.bevel_depth,'count':len(near),'points':near[:15]})
result={'curves_near_mirror_base':out}
