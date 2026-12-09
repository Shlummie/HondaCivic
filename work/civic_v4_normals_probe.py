import bpy
from mathutils import Vector
result={'normals':{n:{'radial_dot_average':sum(p.normal.dot(Vector((p.center.x-1.595,p.center.y,0)).normalized()) for p in bpy.data.objects[n].data.polygons)/len(bpy.data.objects[n].data.polygons),'z_average':sum(p.normal.z for p in bpy.data.objects[n].data.polygons)/len(bpy.data.objects[n].data.polygons)} for n in ['Rear quarter and bumper formed skin','Rear deck and trunk crown','Tail lamp red outer cover -1','Tail lamp red outer cover 1']}}
