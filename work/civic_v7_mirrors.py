from pathlib import Path
exec(Path(r'work/civic_v7_common.py').read_text(),globals())
from mathutils import Matrix,Vector
report=[]
for side in [-1,1]:
    yaw=math.radians(34 if side==-1 else -40)
    hinge=Vector((-.783,side*.785,.983))
    rotation=Matrix.Rotation(yaw,4,'Z')
    transform=Matrix.Translation(hinge)@rotation@Matrix.Translation(-hinge)
    names=['OEM mirror painted cap','OEM mirror rolled rear bezel','OEM mirror reflective glass','OEM mirror glass cut edge','OEM mirror underside drain']
    for label in names:
        o=bpy.data.objects[label+' '+str(side)]
        assert not o.get('v7_inward_adjustment'),'Mirror already adjusted'
        o.matrix_world=transform@o.matrix_world
        o['v7_inward_adjustment']=math.degrees(yaw)
    # Preserve the sail-panel attachment and turn the upper neck with the head.
    o=bpy.data.objects['OEM mirror folding pedestal '+str(side)]
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        t=max(0,min(1,(abs(p.y)-.755)/.063));t=t*t*(3-2*t)
        rot=Matrix.Rotation(yaw*t,3,'Z')
        q=hinge+rot@(p-hinge)
        v.co=o.matrix_world.inverted()@q
    o.data.update()
    n=rotation.to_3x3()@Vector((1,side*.27,-.06)).normalized()
    report.append({'side':'driver' if side<0 else 'passenger','head_yaw_change_degrees':math.degrees(yaw),'rear_face_normal':list(n),'normal_points_inward':n.y*side<0})
plan=bpy.data.objects['Camera - Mirror plan']
plan.rotation_euler=(0,0,0)
plan.location=(-.73,0,3)
plan.rotation_euler[2]=math.pi/2
plan.data.ortho_scale=2.16
save()
Path(r'work/civic-v7-mirror-adjustment.json').write_text(json.dumps(report,indent=2))
result={'mirrors':report}
