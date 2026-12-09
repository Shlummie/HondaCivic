import bpy,json
from mathutils import Vector
from pathlib import Path
WORK=Path(r'work')
s=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=s;dg=bpy.context.evaluated_depsgraph_get();samples=[]
for cam,w,h,points in [('Camera - Passenger side inspection',1400,900,[(600,268),(600,277),(200,361),(1200,427)]),('Camera - Window joint',1200,900,[(900,100),(950,175),(760,60)])]:
    camera=bpy.data.objects[cam];s.camera=camera;s.render.resolution_x=w;s.render.resolution_y=h;frame=camera.data.view_frame(scene=s)
    for px,py in points:
        lx=min(v.x for v in frame)+(max(v.x for v in frame)-min(v.x for v in frame))*px/w
        ly=min(v.y for v in frame)+(max(v.y for v in frame)-min(v.y for v in frame))*(1-py/h)
        if camera.data.type=='ORTHO':origin=camera.matrix_world@Vector((lx,ly,0));direction=camera.matrix_world.to_quaternion()@Vector((0,0,-1))
        else:origin=camera.matrix_world.translation.copy();direction=(camera.matrix_world.to_quaternion()@Vector((lx,ly,frame[0].z))).normalized()
        hits=[]
        for _ in range(4):
            hit,loc,n,idx,o,mat=s.ray_cast(dg,origin,direction)
            if not hit:break
            data={'object':o.name,'point':list(loc),'face':idx,'normal':list(n)}
            if o.type=='MESH' and o.data.uv_layers.get('MaterialPaletteUV'):
                p=o.data.polygons[idx];data['tile']=[int(k*8) for k in o.data.uv_layers['MaterialPaletteUV'].data[p.loop_start].uv]
            hits.append(data);origin=loc+direction*.0001
        samples.append({'camera':cam,'pixel':[px,py],'hits':hits})
ground=bpy.data.objects['Studio ground'];hide=ground.hide_render;ground.hide_render=True
light=bpy.data.lights.new('Temporary underbody audit light','AREA');light.energy=1400;light.shape='DISK';light.size=4
obj=bpy.data.objects.new('Temporary underbody audit light',light);s.collection.objects.link(obj);obj.location=(0,-1,-3);obj.rotation_euler=(Vector((0,0,.5))-obj.location).to_track_quat('-Z','Y').to_euler()
try:
    s.camera=bpy.data.objects['Camera - Underbody'];s.render.resolution_x=1400;s.render.resolution_y=950;s.render.filepath=str(WORK/'Civic_Audit_Underbody.png');bpy.ops.render.render(write_still=True)
finally:
    ground.hide_render=hide;bpy.data.objects.remove(obj,do_unlink=True);bpy.data.lights.remove(light);s.camera=bpy.data.objects['Camera - Front three quarter']
result={'surface_probes':samples,'underbody':str(WORK/'Civic_Audit_Underbody.png')}
