from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree

# Final clearance at the short rounded glass corners.
for side in [-1,1]:
    for name in ['Door side glass','Coupe rear quarter glass']:
        obj=bpy.data.objects[name+' '+str(side)]
        vs=obj.data.vertices
        cx=(min(v.co.x for v in vs)+max(v.co.x for v in vs))/2
        cz=(min(v.co.z for v in vs)+max(v.co.z for v in vs))/2
        rx=(max(v.co.x for v in vs)-min(v.co.x for v in vs))/2
        rz=(max(v.co.z for v in vs)-min(v.co.z for v in vs))/2
        for v in vs:
            old=Vector(cabin_project(v.co.x,v.co.z,side,0))
            depth=(v.co.y-old.y)*side
            nx=cx+(v.co.x-cx)*(1-.002/rx);nz=cz+(v.co.z-cz)*(1-.002/rz)
            v.co=cabin_project(nx,nz,side,depth)
        obj.data.update()
        # A flat bonded black border fills the glass-to-rubber seat without a bulky tube.
        border=bpy.data.objects[name+' bonded black reveal '+str(side)]
        raw=[Vector(p.co[:3]) for p in border.data.splines[0].points]
        centres=sum(raw,Vector())/len(raw)
        rxx=(max(p.x for p in raw)-min(p.x for p in raw))/2
        rzz=(max(p.z for p in raw)-min(p.z for p in raw))/2
        outer=[cabin_project(p.x,p.z,side,.0002) for p in raw]
        inner=[cabin_project(centres.x+(p.x-centres.x)*(1-.007/rxx),centres.z+(p.z-centres.z)*(1-.007/rzz),side,.0002) for p in raw]
        n=len(raw);verts=outer+inner
        mesh(name+' bonded black frit '+str(side),verts,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Black trim','Glazing')

mat('Red lens',(.30,.003,.006),0,.07,.90,.15)
mat('Reverse lens cover',(.82,.88,.94),0,.11,.78,.10)
material('Reverse lens cover').node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.49
for side in [-1,1]:
    cover=bpy.data.objects['Tail lamp red outer cover '+str(side)]
    source_tree=BVHTree.FromPolygons([v.co.copy() for v in cover.data.vertices],[list(p.vertices) for p in cover.data.polygons])
    bm=bmesh.new();bm.from_mesh(cover.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if sum(f.normal.x for f in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(cover.data);bm.free()
    applied_solidify(cover,.0012)
    yc=side*.477;zc=.741;r=.0385
    cutter=cylinder('Clear reverse lens aperture tool',(2.17,yc,zc),r,.35,None,'Construction',axis=(1,0,0),vertices=96)
    boolean_difference(cover,cutter)
    def reverse_surface(y,z):
        hit=source_tree.ray_cast(Vector((4,y,z)),Vector((-1,0,0)))
        if hit[0] is None:raise ValueError('Reverse lens point outside original red lens')
        return tuple(hit[0]+Vector((.00015,0,0)))
    ring=[reverse_surface(yc+(r-.00025)*cos(2*pi*k/128),zc+(r-.00025)*sin(2*pi*k/128)) for k in range(128)]
    clear=patch('Clear reverse lens cover '+str(side),ring,'Reverse lens cover','Lights',rings=18)
    for v in clear.data.vertices:v.co=reverse_surface(v.co.y,v.co.z)
    clear.data.update()
    curve('Reverse lens dividing ring '+str(side),ring,.00065,'Red backing','Lights',True)

paint=material('Paint').node_tree.nodes['Principled BSDF']
paint.inputs['Base Color'].default_value=(.24,.002,.004,1)
material('Paint').diffuse_color=(.24,.002,.004,1)
paint.inputs['Coat Weight'].default_value=.24
paint.inputs['Specular IOR Level'].default_value=.32
paint.inputs['Roughness'].default_value=.235
scene=bpy.context.scene
try:
    scene.view_settings.view_transform='Khronos PBR Neutral'
    scene.view_settings.look='None'
except (TypeError,ValueError):pass
scene.view_settings.exposure=-1.0
scene.cycles.samples=96

cam=bpy.data.objects.get('Camera - Roof inspection')
if not cam:
    data=bpy.data.cameras.new('Camera - Roof inspection');cam=bpy.data.objects.new(data.name,data)
    collection('Studio').objects.link(cam)
cam.location=(0,0,8);aim(cam,(0,0,0));cam.data.type='ORTHO';cam.data.ortho_scale=5.15
cam.rotation_euler.rotate_axis('Z',pi/2)
scene.camera=bpy.data.objects['Camera - Front three quarter']
save()
result={'side_window_extra_clearance_mm':2,'reverse_light_clear_sections':2,'view_transform':scene.view_settings.view_transform}
