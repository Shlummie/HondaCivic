from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
# Restore only the source exterior skin, then cut precise openings for the new mechanics.
source=r'outputs/2004-Honda-Civic-Coupe-Red/2004_Honda_Civic_Coupe_Red.blend'
with bpy.data.libraries.load(source,link=False) as (a,b):b.objects=['Formed body shell']
loaded=b.objects[0];body=bpy.data.objects['Formed body shell']
body.data=loaded.data.copy();bpy.data.objects.remove(loaded,do_unlink=True);body.modifiers.clear()
body.data.materials.clear();body.data.materials.append(material('Paint'))
bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=(1.595,0,0),plane_no=(1,0,0),clear_outer=True)
def cutbox(xa,xb,halfwidth,zmax):
    for co,no in [((xa,0,0),(1,0,0)),((xb,0,0),(1,0,0)),((0,-halfwidth,0),(0,1,0)),((0,halfwidth,0),(0,1,0)),((0,0,zmax),(0,0,1))]:
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0000005,plane_co=co,plane_no=no)
    dead=[]
    for f in bm.faces:
        p=f.calc_center_median()
        if xa-.0000005<p.x<xb+.0000005 and abs(p.y)<halfwidth+.0000005 and p.z<zmax+.0000005:dead.append(f)
    bmesh.ops.delete(bm,geom=dead,context='FACES')
cutbox(-1.96,1.595,.74,.222)
cutbox(-1.96,-.97,.665,.660)
cutbox(.85,1.595,.60,.655)
bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001)
bm.to_mesh(body.data);bm.free()
ref=bpy.data.objects['Reference body surface'].data;ref.calc_loop_triangles();tri=[tuple(t.vertices) for t in ref.loop_triangles]
tree=BVHTree.FromPolygons([v.co.copy() for v in ref.vertices],tri,all_triangles=True)
norms=[]
for v in body.data.vertices:
    p,n,idx,d=tree.find_nearest(v.co);a,b,c=[ref.vertices[k] for k in tri[idx]]
    norms.append(tuple(barycentric_transform(p,a.co,b.co,c.co,a.normal,b.normal,c.normal).normalized()))
body.data.normals_split_custom_set_from_vertices(norms)
body.cycles.shadow_terminator_geometry_offset=.02
# Wheelhouse closing sheets stop above the suspension articulation area.
for side in [-1,1]:
    for label,axle in [('Front',XF),('Rear',XR)]:
        name=label+' inner wheelhouse closing sheet '+str(side);remove_names([name])
        verts=[]
        for k in range(81):
            a=math.radians(18+144*k/80)
            verts.append((axle+.358*cos(a),side*.584,WZ+.358*sin(a)))
        verts += [(axle-.340,side*.584,.414),(axle+.340,side*.584,.414)]
        sheet=mesh(name,verts,[tuple(range(len(verts)))],'Black trim','Underbody',False)
        sol=sheet.modifiers.new('Wheelhouse sheet','SOLIDIFY');sol.thickness=.002
save()
result={'skin_cutouts':'precise engine and rear suspension openings','faces':len(body.data.polygons),'saved':bpy.data.filepath}
