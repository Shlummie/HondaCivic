import bpy,json
from mathutils import Vector
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
camera=bpy.data.objects['Camera - Rear three quarter'];scene.camera=camera;scene.render.resolution_x=1600;scene.render.resolution_y=1022
frame=camera.data.view_frame(scene=scene)
xmin=min(v.x/-v.z for v in frame);xmax=max(v.x/-v.z for v in frame);ymin=min(v.y/-v.z for v in frame);ymax=max(v.y/-v.z for v in frame)
dg=bpy.context.evaluated_depsgraph_get();samples=[]
for px,py in [(1100,470),(1080,480),(1140,477),(1050,475)]:
    direction=(camera.matrix_world.to_quaternion()@Vector((xmin+(xmax-xmin)*px/1600,ymin+(ymax-ymin)*(1-py/1022),-1))).normalized()
    origin=camera.matrix_world.translation.copy();hits=[]
    for i in range(10):
        hit,loc,normal,index,obj,matrix=scene.ray_cast(dg,origin,direction)
        if not hit:break
        data={'object':obj.name,'face':index,'point':list(loc),'normal':list(normal)}
        if obj.type=='MESH' and index>=0:
            f=obj.data.polygons[index];uv=obj.data.uv_layers.get('MaterialPaletteUV')
            if uv:data['tile']=[int(v*8) for v in uv.data[f.loop_start].uv]
        hits.append(data);origin=loc+direction*.0003
    samples.append({'pixel':[px,py],'hits':hits})
result={'samples':samples}
