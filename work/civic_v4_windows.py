from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
from mathutils.geometry import delaunay_2d_cdt

def inpoly(pt,poly):
    x,y=pt;c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
def rounded(poly,d=.007):
    poly=[Vector(p) for p in poly];out=[]
    for i,p in enumerate(poly):
        a=p+(poly[i-1]-p).normalized()*min(d,(poly[i-1]-p).length*.18)
        b=p+(poly[(i+1)%len(poly)]-p).normalized()*min(d,(poly[(i+1)%len(poly)]-p).length*.18)
        for j in range(6):
            t=j/5;out.append(a*(1-t)**2+2*p*t*(1-t)+b*t*t)
    dense=[]
    for a,b in zip(out,out[1:]+out[:1]):
        n=max(1,math.ceil((b-a).length/.012))
        dense.extend(a.lerp(b,k/n) for k in range(n))
    return dense
def inset(poly,d):
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]));sign=1 if area>0 else -1
    out=[]
    for i,p in enumerate(poly):
        a=(p-poly[i-1]).normalized();b=(poly[(i+1)%len(poly)]-p).normalized()
        na=Vector((-a.y,a.x))*sign;nb=Vector((-b.y,b.x))*sign;bis=(na+nb).normalized()
        out.append(p+bis*min(d/max(.2,bis.dot(na)),d*2))
    return out
def side_panel(name,poly,side,offset,matname,group,spacing=.014):
    coords=poly.copy();edges=[(i,(i+1)%len(poly)) for i in range(len(poly))]
    xmin=min(p.x for p in poly);xmax=max(p.x for p in poly);zmin=min(p.y for p in poly);zmax=max(p.y for p in poly)
    nx=max(3,math.ceil((xmax-xmin)/spacing));nz=max(3,math.ceil((zmax-zmin)/spacing))
    for i in range(1,nx):
        for j in range(1,nz):
            p=Vector((lerp(xmin,xmax,i/nx),lerp(zmin,zmax,j/nz)))
            if inpoly(p,poly):coords.append(p)
    cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,.0000003,False)
    faces=[f for f in cf if inpoly(sum((cv[k] for k in f),Vector((0,0)))/len(f),poly)]
    used=sorted({k for f in faces for k in f});ids={k:i for i,k in enumerate(used)}
    obj=mesh(name,[cabin_project(cv[k].x,cv[k].y,side,offset) for k in used],[tuple(ids[k] for k in f) for f in faces],matname,group)
    bm=bmesh.new();bm.from_mesh(obj.data)
    if sum(f.normal.y for f in bm.faces)*side<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data);bm.free()
    return obj

main=[(-.879,.942),(-.715,1.059),(-.334,1.287),(-.131,1.337),(.122,1.344),(.426,1.328),(.487,1.312),(.533,.978),(.12,.965),(-.42,.948)]
main=[(x,z+interp([(-1.1,-.034),(-.97,-.034),(-.86,-.021),(-.72,-.005),(-.64,0),(2,0)],x)) for x,z in main]
quarter=[(.604,.980),(.557,1.302),(.670,1.274),(.881,1.169),(1.176,1.009),(1.139,.996)]
for side in [-1,1]:
    for prefix,outline in [('Door side glass',main),('Coupe rear quarter glass',quarter)]:
        names=[prefix+' '+str(side),prefix+' bonded black reveal '+str(side),prefix+' bonded black frit '+str(side)]
        remove_names(names)
        poly=rounded(outline,.008)
        curve(names[1],[cabin_project(p.x,p.y,side,.001) for p in poly],.0022,'Black trim','Glazing',True)
        inner=inset(poly,.004)
        glass=side_panel(names[0],inner,side,-.0020,'Window glass','Glazing')
        applied_solidify(glass,.0016)
        mod=glass.modifiers.new('Glass cut edge normals','EDGE_SPLIT');mod.split_angle=math.radians(25)
        strip(names[2],[cabin_project(p.x,p.y,side,.0000) for p in poly],[cabin_project(p.x,p.y,side,.0000) for p in inset(poly,.007)],'Black trim','Glazing')
    remove_names(['Satin black B pillar '+str(side),'B pillar door-frame division '+str(side)])
    poly=rounded([(.531,.974),(.486,1.316),(.556,1.306),(.609,.978)],.003)
    pillar=side_panel('Satin black B pillar '+str(side),poly,side,.0024,'Black trim','Trim',.006)
    sol=pillar.modifiers.new('Pressed pillar applique','SOLIDIFY');sol.thickness=.0015;sol.offset=-1
    # A single straight joint separates the door applique from the fixed quarter trim.
    seam=[]
    for i in range(51):
        t=i/50;seam.append(cabin_project(lerp(.566,.522,t),lerp(.980,1.311,t),side,.0030))
    curve('B pillar door-frame division '+str(side),seam,.00065,'Panel gaps','Trim')

# Cut the roof to the same new aperture boundaries, preserving the solid crown.
code=Path(r'work/civic_v2_roof_repair.py').read_text().replace('civic_v2_common.py','civic_v4_common.py').replace(",'Moonroof seal'",'')
exec(code,globals())
# Remove numerical slivers inside the front and rear glass outlines.
holes=[]
for name in ['Front windshield bonded black perimeter','Rear heated glass bonded black perimeter']:
    holes.append([(p.co.x,p.co.y) for p in bpy.data.objects[name].data.splines[0].points])
roof=bpy.data.objects['Continuous roof and A B C pillar shell'];bm=bmesh.new();bm.from_mesh(roof.data)
trim=[f for f in bm.faces if f.calc_area()<3e-9 or any(inpoly((f.calc_center_median().x,f.calc_center_median().y),poly) for poly in holes)]
bmesh.ops.delete(bm,geom=trim,context='FACES');bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(roof.data);bm.free()
roof.data.materials.append(material('Black trim'))
for mod in roof.modifiers:
    if mod.type=='SOLIDIFY':mod.material_offset_rim=1;mod.use_quality_normals=True
mod=roof.modifiers.new('Separate roof skin and window aperture edge normals','EDGE_SPLIT');mod.split_angle=math.radians(22)
save()
result={'rebuilt_side_windows':4,'pillar_appliques':2,'shared_glass_recess_mm':2,'saved':bpy.data.filepath}
