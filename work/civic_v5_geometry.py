from pathlib import Path
exec(Path(r'work/civic_v5_common.py').read_text(),globals())
from mathutils.geometry import delaunay_2d_cdt

def inpoly(pt,poly):
    x,y=pt;c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c

def scale_poly(poly,f,center=None):
    center=Vector(center) if center else sum((Vector(p) for p in poly),Vector((0,0)))/len(poly)
    return [center+(Vector(p)-center)*f for p in poly]

def orient(obj,direction):
    bm=bmesh.new();bm.from_mesh(obj.data);bm.normal_update()
    if sum(f.normal.dot(Vector(direction))*f.calc_area() for f in bm.faces)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data);bm.free();obj.data.update()
    return obj

def ring_mesh(name,loops,mt,group='Trim',cap_start=False,cap_end=False):
    n=len(loops[0]);vs=[tuple(p) for loop in loops for p in loop];fs=[]
    for k in range(len(loops)-1):
        fs.extend((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n))
    if cap_start:fs.append(tuple(range(n-1,-1,-1)))
    if cap_end:fs.append(tuple((len(loops)-1)*n+i for i in range(n)))
    return mesh(name,vs,fs,mt,group)

def domain_mesh(name,outer,holes,surface,mt,group='Lights',spacing=.007,normal=(-1,0,0)):
    coords=[];edges=[]
    for p in [outer]+holes:
        k=len(coords);coords.extend(Vector(t) for t in p)
        edges.extend((k+i,k+(i+1)%len(p)) for i in range(len(p)))
    xmin=min(p[0] for p in outer);xmax=max(p[0] for p in outer)
    ymin=min(p[1] for p in outer);ymax=max(p[1] for p in outer)
    nx=max(3,math.ceil((xmax-xmin)/spacing));ny=max(3,math.ceil((ymax-ymin)/spacing))
    for i in range(1,nx):
        for j in range(1,ny):
            p=Vector((lerp(xmin,xmax,i/nx),lerp(ymin,ymax,j/ny)))
            if inpoly(p,outer) and not any(inpoly(p,h) for h in holes):coords.append(p)
    cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,.0000002,False)
    fs=[]
    for f in cf:
        p=sum((cv[k] for k in f),Vector((0,0)))/len(f)
        if inpoly(p,outer) and not any(inpoly(p,h) for h in holes):fs.append(f)
    used=sorted({k for f in fs for k in f});idx={k:i for i,k in enumerate(used)}
    return orient(mesh(name,[surface(cv[k]) for k in used],[tuple(idx[k] for k in f) for f in fs],mt,group),normal)

def thick(obj,t):
    applied_solidify(obj,t)
    mod=obj.modifiers.new('Separate optical edge normals','EDGE_SPLIT');mod.split_angle=math.radians(40)
    return obj
