from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
from mathutils.geometry import delaunay_2d_cdt

def inside(pt,poly):
    x,z=pt;c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a.y>z)!=(b.y>z) and x<(b.x-a.x)*(z-a.y)/(b.y-a.y)+a.x:c=not c
    return c

def inset(poly,d):
    area=sum(a.x*b.y-b.x*a.y for a,b in zip(poly,poly[1:]+poly[:1]))
    sign=1 if area>0 else -1;out=[]
    for i,p in enumerate(poly):
        a=(p-poly[i-1]).normalized();b=(poly[(i+1)%len(poly)]-p).normalized()
        na=Vector((-a.y,a.x))*sign;nb=Vector((-b.y,b.x))*sign
        bis=(na+nb).normalized();distance=min(d/max(.15,bis.dot(na)),d*2)
        out.append(p+bis*distance)
    return out

fits=[]
for side in [-1,1]:
    for name in ['Door side glass','Coupe rear quarter glass']:
        seal=bpy.data.objects[name+' bonded black reveal '+str(side)]
        raw=[Vector((p.co.x,p.co.z)) for p in seal.data.splines[0].points]
        boundary=inset(raw,.004)
        coords=boundary.copy();edges=[(i,(i+1)%len(boundary)) for i in range(len(boundary))]
        xmin=min(p.x for p in boundary);xmax=max(p.x for p in boundary)
        zmin=min(p.y for p in boundary);zmax=max(p.y for p in boundary)
        for i in range(65):
            x=lerp(xmin,xmax,i/64)
            for j in range(30):
                z=lerp(zmin,zmax,j/29)
                if inside((x,z),boundary):coords.append(Vector((x,z)))
        cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,.0000005,False)
        faces=[f for f in cf if inside(sum((cv[k] for k in f),Vector((0,0)))/len(f),boundary)]
        used=sorted({k for f in faces for k in f});ids={k:i for i,k in enumerate(used)}
        verts=[cabin_project(cv[k].x,cv[k].y,side,.0004) for k in used]
        old=bpy.data.objects[name+' '+str(side)];bpy.data.objects.remove(old,do_unlink=True)
        obj=mesh(name+' '+str(side),verts,[tuple(ids[k] for k in f) for f in faces],'Window glass','Glazing')
        bm=bmesh.new();bm.from_mesh(obj.data)
        if sum(f.normal.y for f in bm.faces)*side<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data);bm.free();applied_solidify(obj,.0016)
        # The narrow black frit covers the bond line and follows the same true inset.
        fritname=name+' bonded black frit '+str(side)
        old=bpy.data.objects.get(fritname)
        if old:bpy.data.objects.remove(old,do_unlink=True)
        inner=inset(raw,.007)
        outer=[cabin_project(p.x,p.y,side,.0001) for p in raw]
        inner=[cabin_project(p.x,p.y,side,.0001) for p in inner]
        n=len(raw)
        mesh(fritname,outer+inner,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Black trim','Glazing')
        fits.append({'name':obj.name,'faces':len(obj.data.polygons)})

# Side-wrapped portions of the rear lenses have thicker projected walls.
for o in collection('Lights').objects:
    if any(o.name.startswith(p) for p in ['Upper stop','Lower signal','Tail lamp optical']):
        if o.type=='MESH':
            for v in o.data.vertices:v.co.x-=.009
            o.data.update()
        elif o.type=='CURVE':
            for spl in o.data.splines:
                for p in spl.points:p.co.x-=.009
save()
result={'glazing_with_true_inset_and_constrained_topology':fits,'rear_optics_additional_depth_mm':9}
