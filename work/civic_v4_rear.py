from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree

def inside2(p,poly):
    x,y=p;c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
def round2(poly,r=.01):
    pts=[Vector(p) for p in poly];out=[]
    for i,p in enumerate(pts):
        a=p+(pts[i-1]-p).normalized()*min(r,(pts[i-1]-p).length*.18)
        b=p+(pts[(i+1)%len(pts)]-p).normalized()*min(r,(pts[(i+1)%len(pts)]-p).length*.18)
        for j in range(6):
            t=j/5;out.append(a*(1-t)**2+2*p*t*(1-t)+b*t*t)
    dense=[]
    for a,b in zip(out,out[1:]+out[:1]):
        n=max(1,math.ceil((b-a).length/.012));dense.extend(a.lerp(b,k/n) for k in range(n))
    return dense
def triangulated(name,outer,holes,project,mt,group='Body',spacing=.015):
    coords=[];edges=[]
    for poly in [outer]+holes:
        start=len(coords);coords.extend(Vector(p) for p in poly);edges.extend((start+i,start+(i+1)%len(poly)) for i in range(len(poly)))
    xmin=min(p[0] for p in outer);xmax=max(p[0] for p in outer);ymin=min(p[1] for p in outer);ymax=max(p[1] for p in outer)
    nx=max(4,math.ceil((xmax-xmin)/spacing));ny=max(4,math.ceil((ymax-ymin)/spacing))
    for i in range(1,nx):
        for j in range(1,ny):
            p=Vector((lerp(xmin,xmax,i/nx),lerp(ymin,ymax,j/ny)))
            if inside2(p,outer) and not any(inside2(p,h) for h in holes):coords.append(p)
    cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,.0000005,False)
    f=[p for p in cf if inside2(sum((cv[k] for k in p),Vector((0,0)))/len(p),outer) and not any(inside2(sum((cv[k] for k in p),Vector((0,0)))/len(p),h) for h in holes)]
    used=sorted({k for p in f for k in p});ids={k:i for i,k in enumerate(used)}
    return mesh(name,[project(*cv[k]) for k in used],[tuple(ids[k] for k in p) for p in f],mt,group)

# Preserve the previous revision's full body reference for joining at the rear quarter.
ref=bpy.data.objects['Reference body surface'];join=1.595
def old_side(z):
    hit,p,n,i=ref.ray_cast(Vector((join,2,z)),Vector((0,-1,0)))
    return p.y if hit and p.y>.6 else .829
def back_x(z):
    return min(LENGTH/2,interp([(.19,2.132),(.22,2.159),(.30,2.200),(.42,LENGTH/2),(.49,2.221),(.535,2.201),(.553,2.179),(.562,2.151),(.576,2.149),(.65,2.163),(.81,2.167),(.925,2.156),(.995,2.135)],z))
def top_z(phi):return .995-.097*abs(sin(phi))**4
def rear_surface(phi,z,offset=0):
    # A superellipse gives the rear a broad, gently crowned face and rounded corners.
    q=abs(phi);x=join+(back_x(z)-join)*max(0,cos(q))**.60
    y=old_side(z)*math.copysign(abs(sin(phi))**.60,phi)
    radial=Vector((cos(phi),sin(phi),0))
    return tuple(Vector((x,y,z))+radial*offset)
def yz_to_phi(y,z):return math.asin(math.copysign(min(.99999,abs(y)/old_side(z))**(1/.60),y))
def rear_yz(y,z,offset=0):return rear_surface(yz_to_phi(y,z),z,offset)

# Remove the old tail assemblies and inaccurate floating rear shut lines.
prefixes=['Tail lamp','Rear lamp','Upper stop','Lower signal','Clear reverse','Reverse lens','Rear plate','Rear display','Rear Honda','CIVIC rear','EX rear','Trunk lid','Trunk lower','Rear bumper quarter','Rear bumper continuous','Rear quarter and bumper','Rear deck and trunk','Painted rear license','Rear license','Trunk lock']
for obj in list(bpy.data.objects):
    if any(obj.name.startswith(s) for s in prefixes):bpy.data.objects.remove(obj,do_unlink=True)
body=bpy.data.objects['Formed body shell'];bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=(join,0,0),plane_no=(1,0,0),clear_outer=True,clear_inner=False)
bm.to_mesh(body.data);bm.free()

lamp_base=[(.355,.947),(.573,.914),(.846,.806),(1.238,.656),(1.041,.628),(.57,.611),(.309,.626),(.340,.787)]
lamp_base=round2(lamp_base,.016)
lamps=[[Vector((p.x*side,p.y)) for p in lamp_base] for side in [-1,1]]
plate_yz=round2([(-.227,.835),(.227,.835),(.250,.804),(.225,.624),(.197,.608),(-.197,.608),(-.225,.624),(-.250,.804)],.011)
plate_uv=[Vector((yz_to_phi(y,z),z)) for y,z in plate_yz]
phis=[lerp(-pi/2,pi/2,i/220) for i in range(221)]
outer=[Vector((p,.190)) for p in phis]
outer += [Vector((pi/2,lerp(.19,top_z(pi/2),i/160))) for i in range(1,160)]
outer += [Vector((p,top_z(p))) for p in reversed(phis)]
outer += [Vector((-pi/2,lerp(top_z(-pi/2),.19,i/160))) for i in range(1,160)]
rear=triangulated('Rear quarter and bumper formed skin',outer,lamps+[plate_uv],rear_surface,'Paint',spacing=.012)
sol=rear.modifiers.new('Rear body skin thickness','SOLIDIFY');sol.thickness=.0025;sol.offset=-1
rear['revision_note']='Continuous rear corner surface, bumper step, real lamp and plate openings.'

# Trunk deck joins the original quarter panel and the new rear edge continuously.
v=[];f=[];nt=65
for phi in phis:
    end=Vector(rear_surface(phi,top_z(phi)));start=Vector(face_project((join,end.y,0),'top',0))
    for j in range(nt):
        t=j/(nt-1);p=start.lerp(end,t);p.z+=.005*sin(pi*t)*(1-(abs(end.y)/.835)**2);v.append(tuple(p))
for i in range(len(phis)-1):
    for j in range(nt-1):
        a=i*nt+j;f.append((a,a+nt,a+nt+1,a+1))
deck=mesh('Rear deck and trunk crown',v,f,'Paint','Body')
bm=bmesh.new();bm.from_mesh(deck.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(deck.data);bm.free()
sol=deck.modifiers.new('Trunk deck skin','SOLIDIFY');sol.thickness=.0025;sol.offset=-1
deck_tree=BVHTree.FromPolygons([p.co.copy() for p in deck.data.vertices],[list(p.vertices) for p in deck.data.polygons])
def deckpoint(x,y,offset=.0006):
    if x<join:return face_project((x,y,0),'top',offset)
    hit=deck_tree.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
    if hit[0] is None:raise ValueError('Deck seam outside surface '+str((x,y)))
    return tuple(hit[0]+Vector((0,0,offset)))

# Painted license pocket, with a recessed back and a shallow upper garnish.
outer3=[Vector(rear_yz(y,z,0)) for y,z in plate_yz]
inner3=[Vector((2.102,y*.91,.725+(z-.725)*.90)) for y,z in plate_yz]
n=len(outer3)
mesh('Painted rear license pocket walls',outer3+inner3,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Paint','Body')
patch('Painted rear license pocket back',inner3,'Paint','Body',rings=15)
cube('Rear license garnish',(2.150,0,.830),(.028,.423,.029),'Paint',.012,'Trim')
cube('Rear plate backing',(2.106,0,.724),(.007,.316,.162),'Black trim',.005,'Trim')
cube('Rear display plate',(2.111,0,.724),(.003,.3048,.1524),'Plate white',.004,'Trim')
text_obj('Rear plate CIVIC','CIVIC',(2.113,0,.713),.046,'Plate ink',(1,0,0),(0,1,0))
text_obj('Rear plate year','HONDA  /  2004',(2.113,0,.779),.013,'Plate ink',(1,0,0),(0,1,0))
for side in [-1,1]:
    cylinder('Rear plate mounting screw '+str(side),(2.115,side*.11,.788),.0032,.002,'Chrome','Trim',axis=(1,0,0),vertices=16)
    cube('Rear license lamp '+str(side),(2.135,side*.112,.814),(.018,.041,.012),'Lens white',.004,'Lights')
cylinder('Trunk lock cylinder',rear_yz(.293,.722,.004),.012,.005,'Black trim','Trim',axis=(1,0,0))
cylinder('Trunk lock chrome face',rear_yz(.293,.722,.007),.0075,.002,'Chrome','Trim',axis=(1,0,0))

# Trunk shut line follows the inner lamp edge and closes just above the bumper.
for side in [-1,1]:
    pts=[deckpoint(1.448,side*.711),deckpoint(1.60,side*.696),deckpoint(1.77,side*.663),deckpoint(1.94,side*.546)]
    endpoint=Vector(rear_surface(side*.355,top_z(.355),.0008));pts.append(tuple(endpoint))
    path=smooth_points(pts,24)
    # Every intermediate point is projected again, so the seam never bridges above the crown.
    fitted=[]
    for x,y,z in path:
        try:fitted.append(deckpoint(x,y,.0008))
        except ValueError:fitted.append(rear_yz(y,min(z,top_z(yz_to_phi(y,z))),.0008))
    lower=smooth_points([(side*.355,top_z(.355),0),(side*.350,.944,0),(side*.335,.79,0),(side*.299,.624,0),(side*.267,.586,0)],24)
    fitted += [rear_surface(p,z,.0008) for p,z,_ in lower]
    curve('Trunk lid fitted shut line '+str(side),fitted,.0012,'Panel gaps','Trim')
curve('Trunk lower shut line',[rear_surface(p,.586,.0008) for p in [lerp(-.267,.267,i/120) for i in range(121)]],.0012,'Panel gaps','Trim')
curve('Rear bumper continuous quarter seam',[rear_surface(p,.561,.0007) for p in phis],.00105,'Panel gaps','Trim')
emblem('Rear Honda emblem',rear_yz(0,.924,.004),.060,.068,(1,0,0),(0,1,0))
text_obj('CIVIC rear badge','CIVIC',rear_yz(-.321,.899,.004),.025,'Chrome',(1,0,0),(0,1,0))
text_obj('EX rear badge','EX',rear_yz(.428,.598,.006),.026,'Chrome',(1,0,0),(0,1,0))

# Triangular ribbed lenses, two red reflector bowls and a clear circular reverse lamp.
mat('Tail lens ruby',(.56,.009,.018),.0,.09,.91,.20)
material('Tail lens ruby').node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.49
mat('Tail reflector red',(.46,.009,.018),.62,.24)
mat('Tail optical red',(.34,.004,.009),.32,.20,.18,.2)
mat('Reverse clear',(.93,.97,1),0,.055,.96,.1)
material('Reverse clear').node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.49
for side,outline in zip([-1,1],lamps):
    curve('Rear lamp fine perimeter seal '+str(side),[rear_surface(p,z,.0007) for p,z in outline],.002,'Black trim','Lights',True)
    backing=triangulated('Tail lamp shaped reflector backing '+str(side),outline,[],lambda p,z:rear_surface(p,z,-.035),'Tail reflector red','Lights',.012)
    reverse_y=side*.487;reverse_z=.722;rr=.043
    reverse_uv=[Vector((yz_to_phi(reverse_y+rr*cos(a),reverse_z+rr*sin(a)),reverse_z+rr*sin(a))) for a in [2*pi*k/96 for k in range(96)]]
    lens=triangulated('Tail lamp red outer cover '+str(side),outline,[reverse_uv],lambda p,z:rear_surface(p,z,.0018),'Tail lens ruby','Lights',.009)
    lens.visible_shadow=False
    sol=lens.modifiers.new('Molded tail lens thickness','SOLIDIFY');sol.thickness=.001;sol.offset=-1
    clear=triangulated('Clear reverse lens cover '+str(side),reverse_uv,[],lambda p,z:rear_surface(p,z,.002),'Reverse clear','Lights',.004)
    clear.visible_shadow=False
    sol=clear.modifiers.new('Reverse cover thickness','SOLIDIFY');sol.thickness=.001;sol.offset=-1
    for label,yc,zc,r,mt in [('Upper stop reflector',.511,.849,.050,'Tail optical red'),('Lower signal reflector',.624,.728,.049,'Tail optical red'),('Clear reverse reflector',.487,.722,.041,'Chrome')]:
        n=80;nr=13;v=[];f=[]
        for j in range(nr):
            t=lerp(.04,1,j/(nr-1));rad=r*t
            for k in range(n):
                a=2*pi*k/n;y=side*yc+rad*cos(a);z=zc+rad*sin(a);p=Vector(rear_yz(y,z,-.006-.026*(1-t*t)));v.append(tuple(p))
        for j in range(nr-1):
            for k in range(n):a=j*n+k;b=j*n+(k+1)%n;f.append((a,b,b+n,a+n))
        mesh(label+' bowl '+str(side),v,f,mt,'Lights',False)
        p=Vector(rear_yz(side*yc,zc,-.021));uv_sphere(label+' bulb '+str(side),tuple(p),(.009,.007,.007),'Lamp glass','Lights')
        for j in range(4):
            rad=r*(.72+j*.082)
            curve(label+' prismatic ring '+str(side)+' '+str(j),[rear_yz(side*yc+rad*cos(a),zc+rad*sin(a),-.004) for a in [2*pi*k/96 for k in range(96)]],.0012,mt,'Lights',True)
    paths=[]
    for j in range(28):
        z=.634+j*.0108;points=[]
        for k in range(181):
            phi=side*lerp(.325,1.20,k/180)
            if inside2((phi,z),outline) and not inside2((phi,z),reverse_uv):points.append(rear_surface(phi,z,-.010))
            elif points:
                if len(points)>2:paths.append(points)
                points=[]
        if len(points)>2:paths.append(points)
    multi_curve('Tail lamp horizontal optical flutes '+str(side),paths,.00125,'Tail optical red','Lights')

# Flush the bottom of the rear roof sail into the trunk, removing the raised lip.
targets=[bpy.data.objects['Continuous roof and A B C pillar shell'],bpy.data.objects['Reference roof envelope'],bpy.data.objects['Rear heated glass'],bpy.data.objects['Rear heated glass bonded black perimeter'],bpy.data.objects['Rear demister and embedded antenna']]
if not root.get('rear_roof_blend_v4'):
    for obj in targets:
        def shift(co):
            if co.x>1.26:
                t=min(1,(co.x-1.26)/.29);co.z-=.014*t*t*(3-2*t)
        if obj.type=='MESH':
            for p in obj.data.vertices:shift(p.co)
            obj.data.update()
        elif obj.type=='CURVE':
            for spl in obj.data.splines:
                for p in spl.points:shift(p.co)
    root['rear_roof_blend_v4']=True
root['revision']='Red solid-roof Civic coupe: rebuilt window joints, rear body and modeled underbody'
save()
result={'rear_skin_faces':len(rear.data.polygons),'new_deck_faces':len(deck.data.polygons),'rear_lamps':'shaped ruby lenses, red bowls and clear reverse optics','saved':bpy.data.filepath}
