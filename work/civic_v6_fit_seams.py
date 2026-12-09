from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
body=bpy.data.objects['Continuous exterior body shell'];body.data.calc_loop_triangles()
tree=BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices],[tuple(t.vertices) for t in body.data.loop_triangles],all_triangles=True)
names=['Fuel filler flap seam']+[n+' '+str(side) for side in [-1,1] for n in ['Long coupe door shut line','Stamped shoulder crease','Trunk lid fitted shut line']]
report=[]
for name in names:
    obj=bpy.data.objects[name];moved=[];misses=[]
    for spl in obj.data.splines:
        for i,p in enumerate(spl.points):
            co=Vector(p.co[:3]);side=1 if co.y>0 else -1
            if name.startswith('Trunk lid'):
                if i<97:origin=Vector((co.x,co.y,3));direction=Vector((0,0,-1))
                else:origin=Vector((3,co.y,co.z));direction=Vector((-1,0,0))
            else:origin=Vector((co.x,side*2,co.z));direction=Vector((0,-side,0))
            q,n,idx,d=tree.ray_cast(origin,direction,3)
            if q is None or (not name.startswith('Trunk lid') and side*q.y<.6):misses.append(i);continue
            offset=.00035 if name.startswith('Stamped') else .00065
            target=q-direction*offset;moved.append((target-co).length);p.co=(*target,1)
    report.append({'curve':name,'points_fitted':len(moved),'ray_misses':misses,'maximum_adjustment_m':max(moved,default=0)})
save()
Path(r'work/civic-v6-seam-fit.json').write_text(json.dumps(report,indent=2))
result={'seams':report}
