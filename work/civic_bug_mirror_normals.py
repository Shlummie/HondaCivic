import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
WORK=Path(r'work')
changes=[]
for level in [0,1,2]:
    o=bpy.data.objects['LOD'+str(level)+' - Exterior details'];m=o.data;uv=m.uv_layers['MaterialPaletteUV'];normals=[n.vector.copy() for n in m.corner_normals];changed=0
    for f in m.polygons:
        coord=uv.data[f.loop_start].uv;tile=int(coord.y*8)*8+int(coord.x*8)
        if tile!=26:continue
        center=o.matrix_world@f.center;side=-1 if center.y<0 else 1
        yaw=math.radians(34 if side==-1 else -40);hinge=Vector((-.783,side*.785,.983));rotation=Matrix.Rotation(yaw,4,'Z');transform=Matrix.Translation(hinge)@rotation@Matrix.Translation(-hinge);inv=transform.inverted()
        wn=(o.matrix_world.to_3x3().inverted().transposed()@f.normal).normalized();axis=(rotation.to_3x3()@Vector((1,side*.27,-.06))).normalized();facing=wn.dot(axis)
        if abs(facing)<.35:
            for li in f.loop_indices:normals[li]=f.normal.copy()
            f.use_smooth=False
        else:
            sign=1 if facing>0 else -1;f.use_smooth=True;k=.0018 if side==1 else .00018
            for li in f.loop_indices:
                p=inv@(o.matrix_world@m.vertices[m.loops[li].vertex_index].co);yy=side*p.y;zz=p.z
                active=1-.7*((yy-.895)/.090)**2-.3*((zz-1.025)/.050)**2>0
                dy=-.27-(k*1.4*(yy-.895)/(.090**2) if active else 0)
                dz=.06-(k*.6*(zz-1.025)/(.050**2) if active else 0)
                n=rotation.to_3x3()@Vector((1,-dy*side,-dz)).normalized();normals[li]=(o.matrix_world.to_3x3().transposed()@n*sign).normalized()
        changed+=1
    m.normals_split_custom_set(normals);changes.append({'level':level,'mirror_faces_with_analytic_normals':changed})
s=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=s;s.render.resolution_x=1200;s.render.resolution_y=800
for camera,file in [('Camera - Driver mirror angle','Civic_Audit_Driver_Mirror.png'),('Camera - Passenger mirror angle','Civic_Audit_Passenger_Mirror.png')]:
    s.camera=bpy.data.objects[camera];s.render.filepath=str(WORK/file);bpy.ops.render.render(write_still=True)
s.camera=bpy.data.objects['Camera - Front three quarter']
(WORK/'civic-bug-mirror-normal-repairs.json').write_text(json.dumps(changes,indent=2))
result={'mirror_normal_repairs':changes}
