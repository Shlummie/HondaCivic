import bpy, bmesh, math, json
from mathutils import Vector
from math import sin, cos, pi, sqrt
from pathlib import Path

OUT = Path(r'outputs/2004-Honda-Civic-Coupe')
OUT.mkdir(exist_ok=True)
LENGTH = 175.4 * .0254
WIDTH = 66.7 * .0254
HEIGHT = 55.1 * .0254
WHEELBASE = 103.1 * .0254
TRACK = 57.8 * .0254
XF = -1.32
XR = XF + WHEELBASE
WZ = .3035

def collection(name):
    key = 'Civic.' + name
    col = bpy.data.collections.get(key)
    if col is None:
        col = bpy.data.collections.new(key)
        bpy.context.scene.collection.children.link(col)
    return col

def link_object(obj, group='Body', parent=True):
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection(group).objects.link(obj)
    if parent and bpy.data.objects.get('Civic 2004 EX - Vehicle'):
        obj.parent = bpy.data.objects['Civic 2004 EX - Vehicle']
    return obj

def mat(name, color, metallic=0, rough=.4, transmission=0, coat=0):
    key='Civic / '+name
    material=bpy.data.materials.get(key) or bpy.data.materials.new(key)
    material.use_nodes=True
    material.diffuse_color=(*color,1)
    bs=material.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metallic
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Transmission Weight'].default_value=transmission
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=.12
    return material

def material(name):
    return bpy.data.materials['Civic / '+name]

def mesh(name, vertices, faces, material_name='Paint', group='Body', smooth=True):
    data=bpy.data.meshes.new(name+' mesh')
    data.from_pydata(vertices,[],faces)
    data.update()
    bm=bmesh.new(); bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(data); bm.free()
    obj=bpy.data.objects.new(name,data)
    collection(group).objects.link(obj)
    if bpy.data.objects.get('Civic 2004 EX - Vehicle'):
        obj.parent=bpy.data.objects['Civic 2004 EX - Vehicle']
    if material_name:
        data.materials.append(material(material_name))
    if smooth:
        for poly in data.polygons: poly.use_smooth=True
    return obj

def bevel(obj, width=.005, segments=3):
    mod=obj.modifiers.new('Edge radii','BEVEL'); mod.width=width; mod.segments=segments
    mod.limit_method='ANGLE'; mod.angle_limit=.4
    return obj

def cube(name, loc, dims, material_name='Paint', radius=.008, group='Body', rotation=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj=bpy.context.object; obj.name=name; obj.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rotation: obj.rotation_euler=rotation
    link_object(obj,group)
    obj.data.materials.append(material(material_name))
    if radius: bevel(obj,radius,4)
    return obj

def uv_sphere(name, loc, scale, material_name, group='Trim'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,location=loc)
    obj=bpy.context.object; obj.name=name; obj.scale=scale
    link_object(obj,group)
    obj.data.materials.append(material(material_name))
    for p in obj.data.polygons:p.use_smooth=True
    return obj

def cylinder(name, loc, radius, depth, material_name, group='Wheels', axis=(0,1,0), vertices=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc)
    obj=bpy.context.object;obj.name=name
    obj.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    link_object(obj,group)
    if material_name:obj.data.materials.append(material(material_name))
    bevel(obj,min(.002,depth/4),2)
    for p in obj.data.polygons:p.use_smooth=True
    return obj

def curve(name, points, radius, material_name, group='Trim', closed=False):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=12
    data.bevel_depth=radius;data.bevel_resolution=3
    spline=data.splines.new('POLY');spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points):p.co=(*co,1)
    spline.use_cyclic_u=closed
    obj=bpy.data.objects.new(name,data);collection(group).objects.link(obj)
    obj.parent=bpy.data.objects.get('Civic 2004 EX - Vehicle')
    data.materials.append(material(material_name))
    return obj

def multi_curve(name, paths, radius, material_name, group='Trim'):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=radius;data.bevel_resolution=2
    for points in paths:
        spline=data.splines.new('POLY');spline.points.add(len(points)-1)
        for p,co in zip(spline.points,points):p.co=(*co,1)
    obj=bpy.data.objects.new(name,data);collection(group).objects.link(obj)
    obj.parent=bpy.data.objects.get('Civic 2004 EX - Vehicle')
    data.materials.append(material(material_name))
    return obj

def lerp(a,b,t):return a+(b-a)*t

def interp(keys,x):
    if x<=keys[0][0]:return keys[0][1]
    if x>=keys[-1][0]:return keys[-1][1]
    for i in range(len(keys)-1):
        x0,y0=keys[i];x1,y1=keys[i+1]
        if x0<=x<=x1:
            t=(x-x0)/(x1-x0)
            m0=(keys[i+1][1]-keys[max(0,i-1)][1])/(keys[i+1][0]-keys[max(0,i-1)][0])
            m1=(keys[min(len(keys)-1,i+2)][1]-keys[i][1])/(keys[min(len(keys)-1,i+2)][0]-keys[i][0])
            return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*(x1-x0)*m0+(-2*t**3+3*t*t)*y1+(t**3-t*t)*(x1-x0)*m1

def smooth_points(points, steps=8, closed=False):
    pts=[Vector(p) for p in points]; out=[];n=len(pts)
    for i in range(n if closed else n-1):
        p0=pts[(i-1)%n] if closed or i else pts[0]
        p1=pts[i];p2=pts[(i+1)%n]
        p3=pts[(i+2)%n] if closed or i+2<n else pts[-1]
        for j in range(steps):
            t=j/steps
            co=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
            out.append(tuple(co))
    if not closed:out.append(tuple(pts[-1]))
    return out

def strip(name, first, second, material_name='Paint', group='Body'):
    assert len(first)==len(second)
    verts=first+second;n=len(first)
    return mesh(name,verts,[(i,i+1,n+i+1,n+i) for i in range(n-1)],material_name,group)

def patch(name, boundary, material_name, group='Lights', bulge=(0,0,0), rings=5):
    pts=[Vector(p) for p in boundary];center=sum(pts,Vector())/len(pts);n=len(pts)
    verts=[tuple(p) for p in pts];faces=[]
    for k in range(1,rings):
        t=k/rings
        for p in pts:verts.append(tuple(p.lerp(center,t)+Vector(bulge)*sin(t*pi/2)))
        a=(k-1)*n;b=k*n
        faces.extend([(a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n)])
    verts.append(tuple(center+Vector(bulge)));a=(rings-1)*n;c=len(verts)-1
    faces.extend([(a+i,a+(i+1)%n,c) for i in range(n)])
    return mesh(name,verts,faces,material_name,group)

def boolean_difference(obj,cutter):
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('Formed opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)

def prism_x(name, yz, xa, xb):
    n=len(yz);verts=[(x,y,z) for x in (xa,xb) for y,z in yz]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,verts,faces,None,'Construction',False)

def width_at(x):
    return min(WIDTH/2,interp([(-LENGTH/2,.690),(-2.17,.776),(-1.99,.819),(-1.70,.838),(-1.32,WIDTH/2),(-.80,.830),(0,.831),(.75,.841),(1.30,WIDTH/2),(1.80,.835),(2.10,.796),(LENGTH/2,.707)],x))

def top_at(x):
    return interp([(-LENGTH/2,.777),(-2.1,.796),(-1.8,.825),(-1.32,.855),(-.94,.895),(-.65,.914),(0,.923),(.7,.946),(1.3,.968),(1.6,.963),(1.95,.939),(LENGTH/2,.909)],x)

def body_top(x,y):
    f=abs(y)/width_at(x)
    return top_at(x)-(.016*f*f+.025*f**8)

def body_side(x,z,side):
    # Longitudinal surface approximation for applied trim and shut lines.
    t=top_at(x)-z
    f=interp([(0,.92),(.08,.977),(.13,1),(.23,1),(.34,.985),(.60,.94),(.76,.84)],t)
    return (x,side*(width_at(x)*f+.003),z)

def cabin_side(x,z,side,offset=0):
    return (x,side*(.788-.395*(z-.89)+offset),z)

def front_x(y,z=0):return -LENGTH/2+.17*(abs(y)/.847)**2
def rear_x(y,z=0):return LENGTH/2-.20*(abs(y)/.847)**2

def text_obj(name, text, loc, size, material_name, normal=(1,0,0), horizontal=(0,1,0), group='Trim'):
    from mathutils import Matrix
    data=bpy.data.curves.new(name,'FONT');data.body=text;data.size=size;data.align_x='CENTER';data.align_y='CENTER';data.extrude=.00065;data.bevel_depth=.0003
    data.space_character=1.08
    obj=bpy.data.objects.new(name,data);collection(group).objects.link(obj);obj.location=loc
    xx=Vector(horizontal).normalized();zz=Vector(normal).normalized();yy=zz.cross(xx).normalized()
    obj.rotation_euler=Matrix((xx,yy,zz)).transposed().to_euler()
    obj.parent=bpy.data.objects.get('Civic 2004 EX - Vehicle');data.materials.append(material(material_name));return obj

def emblem(name, center, width, height, normal, horizontal, group='Trim'):
    c=Vector(center);n=Vector(normal).normalized();h=Vector(horizontal).normalized();up=n.cross(h).normalized()
    def point(u,v,depth=0):return tuple(c+h*u*width+up*v*height+n*depth)
    rect=[(-.46,-.37),(-.5,.35),(-.35,.49),(.35,.49),(.5,.35),(.46,-.37),(.32,-.49),(-.32,-.49)]
    curve(name+' frame',smooth_points([point(u,v) for u,v in rect],5,True),width*.036,'Chrome',group,True)
    for k,coords in enumerate([[(-.28,.34),(-.20,-.34)],[ (.28,.34),(.20,-.34)],[(-.245,-.015),(.245,-.015)]]):
        curve(name+' H '+str(k),[point(u,v,.001) for u,v in coords],width*.050,'Chrome',group)

def aim(obj,at):obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()
