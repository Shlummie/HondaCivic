from pathlib import Path
exec(Path(r'work/civic_v5_geometry.py').read_text(),globals())
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
bpy.context.window.scene=bpy.data.scenes['Civic - Exterior']
for obj in list(collection('Lights').objects):
    if obj.name.startswith(('Main halogen reflector','Inner high beam reflector','Amber indicator optic','Amber lens ribbing','Headlight inner chrome housing','Headlight black edge seal','Facelift molded clear headlight cover','OEM headlamp ')):
        bpy.data.objects.remove(obj,do_unlink=True)
remove_names(['Headlamp aperture correction skin '+str(s) for s in [-1,1]])
mat('Headlamp stamped silver',(.66,.70,.74),.92,.18)
mat('Headlamp reflector aluminum',(.79,.82,.86),1,.072)
mat('Headlamp rib silver',(.47,.51,.55),.94,.12)
mat('Headlamp bulb shield',(.23,.25,.27),.87,.24)
mat('Headlamp amber prism',(.92,.23,.007),.02,.17,.55)
material('Headlamp amber prism').node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.48
mat('Headlamp amber backing',(.75,.14,.003),.45,.27)
mat('Headlamp clear polycarbonate',(.995,.999,1),0,.012,1)
material('Headlamp clear polycarbonate').node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.47

oldhead=[(.384,.625),(.413,.699),(.515,.761),(.658,.829),(.697,.822),(.759,.786),(.793,.717),(.802,.662),(.727,.637),(.507,.620)]
newhead=[(.391,.628),(.420,.696),(.518,.750),(.625,.782),(.694,.790),(.752,.759),(.783,.713),(.792,.668),(.724,.643),(.508,.625)]
oldpoly=[Vector((p[1],p[2])) for p in smooth_points([(0,y,z) for y,z in oldhead],8,True)]
outline=[Vector((p[1],p[2])) for p in smooth_points([(0,y,z) for y,z in newhead],8,True)]
ref=bpy.data.objects['Reference body surface']
ref.data.calc_loop_triangles();tri=[tuple(t.vertices) for t in ref.data.loop_triangles]
tree=BVHTree.FromPolygons([v.co.copy() for v in ref.data.vertices],tri,all_triangles=True)
def body_normal(co):
    p,n,idx,d=tree.find_nearest(co);a,b,c=[ref.data.vertices[k] for k in tri[idx]]
    return barycentric_transform(p,a.co,b.co,c.co,a.normal,b.normal,c.normal).normalized()
def project(y,z,side):
    hit,p,n,idx=ref.ray_cast(Vector((-4,side*y,z)),Vector((1,0,0)))
    if not hit:raise RuntimeError('Headlamp projection miss')
    return p

# An interpolating thin-plate surface gives the lens a smooth crown while exactly fitting its perimeter.
xy=np.array([[(p.x-.60)/.20,(p.y-.70)/.10] for p in outline])
values=np.array([project(p.x,p.y,-1).x for p in outline])
def kernel(r2):return .5*r2*np.log(np.maximum(r2,1e-18))
dist=((xy[:,None,:]-xy[None,:,:])**2).sum(2)
P=np.column_stack([np.ones(len(xy)),xy]);N=len(xy)
A=np.zeros((N+3,N+3));A[:N,:N]=kernel(dist);A[:N,N:]=P;A[N:,:N]=P.T
coeff=np.linalg.solve(A,np.r_[values,[0,0,0]])
def lens_x(y,z):
    q=np.array([(y-.60)/.20,(z-.70)/.10]);r2=((xy-q)**2).sum(1)
    return float(kernel(r2)@coeff[:N]+np.r_[1,q]@coeff[N:])-.001

highraw=[(.409,.639),(.419,.672),(.439,.695),(.476,.710),(.506,.695),(.521,.671),(.506,.642),(.468,.632)]
lowraw=[(.550,.650),(.541,.690),(.551,.728),(.581,.755),(.623,.768),(.671,.758),(.711,.733),(.716,.690),(.687,.656),(.617,.644)]
amberraw=[(.734,.750),(.733,.770),(.747,.755),(.767,.730),(.779,.699),(.781,.676),(.764,.660),(.746,.674)]
def poly2(raw,steps=10):return [Vector((p[1],p[2])) for p in smooth_points([(0,y,z) for y,z in raw],steps,True)]
high=[Vector((.465+.043*cos(2*pi*i/120),.674+.041*sin(2*pi*i/120))) for i in range(120)]
low=[Vector((.628+.080*cos(2*pi*i/160),.709+.063*sin(2*pi*i/160))) for i in range(160)]
amber=poly2(amberraw)
assert all(inpoly(p,outline) for p in high+low+amber),'Optic outside lens outline'
depth=.013
for side in [-1,1]:
    key=str(side)
    # Reuse the original skin triangles between the previous and corrected apertures.
    skin=ref.copy();skin.data=ref.data.copy();skin.name='Headlamp aperture correction skin '+key
    collection('Body').objects.link(skin);skin.parent=root;skin.hide_render=False;skin.hide_viewport=False;skin.hide_set(False)
    skin.modifiers.clear()
    cutter=prism_x('Old lamp aperture boundary',[(side*p.x,p.y) for p in oldpoly],-2.5,-1.48)
    bpy.ops.object.select_all(action='DESELECT');skin.select_set(True);bpy.context.view_layer.objects.active=skin
    mod=skin.modifiers.new('Restore old upper corner','BOOLEAN');mod.operation='INTERSECT';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
    boolean_difference(skin,prism_x('Corrected lamp aperture',[(side*p.x,p.y) for p in outline],-2.5,-1.48))
    assert len(skin.data.polygons)>5,'Empty aperture correction skin'
    skin.data.materials.clear();skin.data.materials.append(material('Paint'))
    for p in skin.data.polygons:p.use_smooth=True
    skin.data.normals_split_custom_set_from_vertices([tuple(body_normal(v.co)) for v in skin.data.vertices])
    skin.cycles.shadow_terminator_geometry_offset=.02
    # Seal, rear case and stamped silver bezel share the same fitted surface.
    face=lambda p,d=0:(lens_x(p.x,p.y)+d,side*p.x,p.y)
    curve('OEM headlamp perimeter seal '+key,[face(p,.0004) for p in outline],.0018,'Panel gaps','Lights',True)
    shell=domain_mesh('OEM headlamp rear casing '+key,scale_poly(outline,.985),[high,low],lambda p:face(p,.070),'Black trim','Lights',.009)
    thick(shell,.0018)
    rim_outer=scale_poly(outline,.989);rim_inner=scale_poly(outline,.965)
    ring_mesh('OEM headlamp casing sidewalls '+key,[[face(p,.003) for p in rim_outer],[face(p,.070) for p in rim_outer]],'Black trim','Lights')
    bezel=domain_mesh('OEM headlamp stamped silver bezel '+key,rim_inner,[high,low,amber],lambda p:face(p,depth),'Headlamp stamped silver','Lights',.005)
    ring_mesh('OEM headlamp bezel rolled outer edge '+key,[[face(p,depth) for p in rim_inner],[face(p,.006) for p in rim_outer]],'Headlamp rib silver','Lights')
    # Each optical chamber is a faceted freeform reflector with its own physical depth.
    for label,poly,ctr,deep,ry,rz in [('low beam',low,Vector((.628,.709)),.046,.080,.063),('high beam',high,Vector((.465,.674)),.030,.043,.041)]:
        # A freeform reflector follows the swept cover with a shallow rolled surround.
        plane=max(lens_x(p.x,p.y) for p in poly)+.008
        rearloop=[face(p,depth+deep+.013) for p in poly]
        ring_mesh('OEM headlamp '+label+' rear bulb carrier wall '+key,[[face(p,.070) for p in poly],rearloop],'Black trim','Lights')
        domain_mesh('OEM headlamp '+label+' rear bulb carrier '+key,poly,[],lambda p:face(p,depth+deep+.013),'Black trim','Lights',.006)
        reflector_edge=scale_poly(poly,.94,ctr)
        surround=ring_mesh('OEM headlamp '+label+' tapered chamber wall '+key,[[face(p,depth) for p in poly],[face(p,depth+.004) for p in reflector_edge]],'Headlamp stamped silver','Lights')
        orient(surround,(-1,0,0))
        nu=48 if label=='low beam' else 36;nv=24
        verts=[];faces=[]
        for i in range(nu+1):
            u=-1+2*i/nu;bound=sqrt(max(0,1-u*u))
            for j in range(nv+1):
                v=(-1+2*j/nv)*bound
                y=ctr.x+ry*.94*u;z=ctr.y+rz*.94*v
                # Shallow vertical optical facets are actual surface geometry.
                flute=.0014*(1-abs(2*((i/2)%1)-1))*max(0,1-u*u-v*v)
                x=lens_x(y,z)+depth+.004+deep*(1-u*u-v*v)+flute
                verts.append((x,side*y,z))
        for i in range(nu):
            for j in range(nv):
                a=i*(nv+1)+j;b=(i+1)*(nv+1)+j
                faces.append((a,b,b+1,a+1))
        bowl=orient(mesh('OEM headlamp '+label+' faceted reflector '+key,verts,faces,'Headlamp reflector aluminum','Lights',False),(-1,0,0))
        bm=bmesh.new();bm.from_mesh(bowl.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0000005);bm.to_mesh(bowl.data);bm.free()
        curve('OEM headlamp '+label+' fine reflector rim '+key,[face(p,depth-.0004) for p in poly],.0013,'Headlamp rib silver','Lights',True)
        socket_x=lens_x(ctr.x,ctr.y)+depth+.004+deep+.001
        cylinder('OEM headlamp '+label+' bulb socket '+key,(socket_x,side*ctr.x,ctr.y),.010,.012,'Black trim','Lights',(-1,0,0),48)
        bulb_x=socket_x-.017
        cylinder('OEM headlamp '+label+' halogen capsule '+key,(bulb_x,side*ctr.x,ctr.y),.0038,.021,'Lamp glass','Lights',(-1,0,0),32)
        if label=='low beam':
            capx=socket_x-.032
            uv_sphere('OEM headlamp low beam glare shield '+key,(capx,side*ctr.x,ctr.y),(.004,.0115,.0105),'Headlamp rib silver','Lights')
            curve('OEM headlamp low beam shield support '+key,[(capx,side*ctr.x,ctr.y-.010),(capx+.003,side*ctr.x,ctr.y-.024),(lens_x(ctr.x,ctr.y-.049)+depth+.018,side*ctr.x,ctr.y-.049)],.0013,'Headlamp rib silver','Lights')
        else:
            uv_sphere('OEM headlamp high beam bulb tip '+key,(bulb_x-.011,side*ctr.x,ctr.y),(.0035,.0038,.0038),'Headlamp bulb shield','Lights')
    # The amber corner follows the housing instead of floating as a separate block.
    amberctr=Vector((.755,.716));cornerloops=[]
    for k in range(14):
        f=1-k/14
        cornerloops.append([face(p,.022+.023*(1-f*f)) for p in scale_poly(amber,f,amberctr)])
    turnback=ring_mesh('OEM headlamp amber reflector backing '+key,cornerloops,'Headlamp reflector aluminum','Lights',cap_end=True)
    orient(turnback,(-1,0,0))
    for p in turnback.data.polygons:p.use_smooth=False
    turn=domain_mesh('OEM headlamp amber prismatic cover '+key,scale_poly(amber,.975),[],lambda p:face(p,.017),'Headlamp clear polycarbonate','Lights',.003)
    thick(turn,.001)
    bulbpos=Vector((.750,.734))
    bulb_x=lens_x(bulbpos.x,bulbpos.y)+.032
    cylinder('OEM headlamp corner bulb socket '+key,(bulb_x+.012,side*bulbpos.x,bulbpos.y),.007,.014,'Headlamp bulb shield','Lights',(-1,0,0),32)
    uv_sphere('OEM headlamp amber turn bulb '+key,(bulb_x,side*bulbpos.x,bulbpos.y),(.008,.009,.009),'Headlamp amber prism','Lights')
    grooves=[]
    for y in np.arange(.737,.781,.0028):
        path=[]
        for z in np.arange(.662,.773,.0015):
            p=Vector((float(y),float(z)))
            if inpoly(p,scale_poly(amber,.93)):path.append(face(p,.0166))
        if len(path)>2:grooves.append(path)
    multi_curve('OEM headlamp amber optical flutes '+key,grooves,.00035,'Headlamp clear polycarbonate','Lights')
    curve('OEM headlamp amber divider '+key,[face(p,depth-.0004) for p in amber],.0009,'Headlamp rib silver','Lights',True)
    lenspoly=scale_poly(outline,.992)
    lens=domain_mesh('OEM headlamp smooth clear lens '+key,lenspoly,[],lambda p:face(p,-.0007),'Headlamp clear polycarbonate','Lights',.004)
    thick(lens,.0015);lens.visible_shadow=False
    # Fine molded perimeter rib, without adding decorative light rings.
    curve('OEM headlamp lens molding edge '+key,[face(p,-.0006) for p in lenspoly],.00065,'Headlamp clear polycarbonate','Lights',True)

payload={'outline_yz':[[p.x,p.y] for p in outline],'lens_coefficients':coeff.tolist(),'lens_control_xy':xy.tolist(),'optics':{'low':[[p.x,p.y] for p in low],'high':[[p.x,p.y] for p in high],'amber':[[p.x,p.y] for p in amber]},'lens_depth_range_x':list(map(float,[min(values),max(values)]))}
Path(r'work/civic-v5-head-design.json').write_text(json.dumps(payload,indent=2))
save()
result={'headlamps_rebuilt':2,'new_lens_boundary_x':payload['lens_depth_range_x'],'old_tip_x':-1.62,'saved':bpy.data.filepath}
