from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree

def outer_normals(obj,axis,side=1):
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if sum(f.normal[axis] for f in bm.faces)*side<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data);bm.free()

# Glazing sits inside the metal opening, while the separate rubber gasket spans the joint.
glassfits=[]
for side in [-1,1]:
    for base in ['Door side glass','Coupe rear quarter glass']:
        name=base+' '+str(side);border=bpy.data.objects[base+' bonded black reveal '+str(side)]
        raw=[Vector(p.co[:3]) for p in border.data.splines[0].points]
        cx=sum(p.x for p in raw)/len(raw);cz=sum(p.z for p in raw)/len(raw)
        rx=(max(p.x for p in raw)-min(p.x for p in raw))/2
        rz=(max(p.z for p in raw)-min(p.z for p in raw))/2
        pts=[cabin_project(cx+(p.x-cx)*(1-.003/rx),cz+(p.z-cz)*(1-.003/rz),side,.0004) for p in raw]
        old=bpy.data.objects[name];bpy.data.objects.remove(old,do_unlink=True)
        obj=patch(name,pts,'Window glass','Glazing',rings=36)
        for v in obj.data.vertices:v.co=cabin_project(v.co.x,v.co.z,side,.0004)
        obj.data.update();outer_normals(obj,1,side);applied_solidify(obj,.0016)
        glassfits.append(name)

for name in ['Front windshield','Rear heated glass']:
    raw=[Vector(p.co[:3]) for p in bpy.data.objects[name+' bonded black perimeter'].data.splines[0].points]
    cx=(max(p.x for p in raw)+min(p.x for p in raw))/2;cy=0
    rx=(max(p.x for p in raw)-min(p.x for p in raw))/2;ry=max(abs(p.y) for p in raw)
    pts=[roof_project(cx+(p.x-cx)*(1-.003/rx),p.y*(1-.003/ry),.0006) for p in raw]
    old=bpy.data.objects[name];bpy.data.objects.remove(old,do_unlink=True)
    obj=patch(name,pts,'Window glass','Glazing',rings=55)
    for v in obj.data.vertices:v.co=roof_project(v.co.x,v.co.y,.0006)
    obj.data.update();outer_normals(obj,2);applied_solidify(obj,.0016)
    glassfits.append(name)

# Keep the reflective bowls, trim rings and signal optics behind the clear covers.
for side in [-1,1]:
    for o in collection('Lights').objects:
        if not any(o.name.startswith(p) for p in ['Main halogen','Inner high beam','Amber']):continue
        if ' '+str(side) not in o.name:continue
        if o.type=='MESH':
            for v in o.data.vertices:v.co.x+=.007
            o.data.update()
        elif o.type=='CURVE':
            for spl in o.data.splines:
                for p in spl.points:p.co.x+=.007
    name='Facelift molded clear headlight cover '+str(side)
    border=bpy.data.objects['Headlight black edge seal '+str(side)]
    raw=[Vector(p.co[:3]) for p in border.data.splines[0].points]
    cy=sum(p.y for p in raw)/len(raw);cz=sum(p.z for p in raw)/len(raw)
    ry=(max(p.y for p in raw)-min(p.y for p in raw))/2;rz=(max(p.z for p in raw)-min(p.z for p in raw))/2
    pts=[face_project((0,cy+(p.y-cy)*(1-.002/ry),cz+(p.z-cz)*(1-.002/rz)),'front',.0025) for p in raw]
    bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
    lens=patch(name,pts,'Lamp glass','Lights',rings=55)
    for v in lens.data.vertices:v.co=face_project(v.co,'front',.0025)
    lens.data.update();outer_normals(lens,0,-1);applied_solidify(lens,.0012)

    cover=bpy.data.objects['Tail lamp red outer cover '+str(side)]
    tree=BVHTree.FromPolygons([v.co.copy() for v in cover.data.vertices],[list(p.vertices) for p in cover.data.polygons])
    def behind_cover(co,depth):
        co=Vector(co);hit=tree.ray_cast(Vector((4,co.y,co.z)),Vector((-1,0,0)))
        if hit[0] is not None:return tuple(hit[0]+Vector((-depth,0,0)))
        return tuple(co)
    for o in collection('Lights').objects:
        if not any(o.name.startswith(p) for p in ['Upper stop','Lower signal','Clear reverse','Tail lamp optical']):continue
        if ' '+str(side) not in o.name:continue
        if o.type=='MESH':
            for v in o.data.vertices:v.co=behind_cover(v.co,.0035)
            o.data.update()
        elif o.type=='CURVE':
            for spl in o.data.splines:
                for p in spl.points:p.co=(*behind_cover(p.co[:3],.0027),1)

# The mirrored insert needs a real recess in its housing, not a second coincident surface.
for side in [-1,1]:
    housing=bpy.data.objects['Stock mirror molded shell '+str(side)]
    border=bpy.data.objects['Mirror glass gasket '+str(side)]
    points=[p.co for p in border.data.splines[0].points]
    yz=[(p.y,p.z) for p in points]
    boolean_difference(housing,prism_x('Mirror insert recess cutter',yz,-.684,-.58))

# Smooth the skin's highlights without rounding away the fitted openings.
body=bpy.data.objects['Formed body shell']
normal=body.modifiers.get('Uncut skin surface normals') or body.modifiers.new('Uncut skin surface normals','DATA_TRANSFER')
normal.object=bpy.data.objects['Reference body surface'];normal.use_loop_data=True
normal.data_types_loops={'CUSTOM_NORMAL'};normal.loop_mapping='POLYINTERP_NEAREST'
idx=body.modifiers.find(normal.name);body.modifiers.move(idx,0)
save()
result={'fitted_glass':glassfits,'headlamp_internals_recessed_mm':7,'rear_optics_recessed_mm':3.5,'mirror_insert_recesses':2}
