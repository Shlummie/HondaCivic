from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
# Recess the remaining front glass corner by a small controlled margin.
for side in [-1,1]:
    obj=bpy.data.objects['Door side glass '+str(side)];vs=obj.data.vertices
    cx=(min(v.co.x for v in vs)+max(v.co.x for v in vs))/2;cz=(min(v.co.z for v in vs)+max(v.co.z for v in vs))/2
    rx=(max(v.co.x for v in vs)-min(v.co.x for v in vs))/2;rz=(max(v.co.z for v in vs)-min(v.co.z for v in vs))/2
    for v in vs:
        old=Vector(cabin_project(v.co.x,v.co.z,side,0));depth=side*(v.co.y-old.y)
        v.co=cabin_project(cx+(v.co.x-cx)*(1-.0018/rx),cz+(v.co.z-cz)*(1-.0018/rz),side,depth)
    obj.data.update()

# Rebuild only the tail lenses with true perimeter clearance and a separate clear insert.
code=Path(r'work/civic_v4_rear.py').read_text()
exec(code[:code.index('# Remove the old tail assemblies')],globals())
def inset2(poly,d):
    p=[Vector(q) for q in poly];area=sum(a.x*b.y-b.x*a.y for a,b in zip(p,p[1:]+p[:1]));sgn=1 if area>0 else -1;out=[]
    for i,v in enumerate(p):
        a=(v-p[i-1]).normalized();b=(p[(i+1)%len(p)]-v).normalized();na=Vector((-a.y,a.x))*sgn;nb=Vector((-b.y,b.x))*sgn;n=(na+nb).normalized()
        out.append(v+n*min(d/max(.25,n.dot(na)),d*2))
    return out
for side in [-1,1]:
    outline=round2([(.355,.947),(.573,.914),(.846,.806),(1.238,.656),(1.041,.628),(.57,.611),(.309,.626),(.340,.787)],.016)
    outline=[Vector((p.x*side,p.y)) for p in outline]
    inset=inset2(outline,.0018)
    rr=.043;yc=side*.487;zc=.722
    reverse=[Vector((yz_to_phi(yc+rr*cos(a),zc+rr*sin(a)),zc+rr*sin(a))) for a in [2*pi*k/128 for k in range(128)]]
    remove_names(['Tail lamp red outer cover '+str(side),'Clear reverse lens cover '+str(side)])
    lens=triangulated('Tail lamp red outer cover '+str(side),inset,[reverse],lambda p,z:rear_surface(p,z,.0025),'Tail lens ruby','Lights',.009)
    clearpoly=inset2(reverse,.00065)
    clear=triangulated('Clear reverse lens cover '+str(side),clearpoly,[],lambda p,z:rear_surface(p,z,.0025),'Reverse clear','Lights',.004)
    for o in [lens,clear]:
        bm=bmesh.new();bm.from_mesh(o.data)
        if sum(f.normal.dot(Vector((f.calc_center_median().x-join,f.calc_center_median().y,0))) for f in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(o.data);bm.free()
        sol=o.modifiers.new('Molded lens thickness','SOLIDIFY');sol.thickness=.0008;sol.offset=-1;o.visible_shadow=False
    curve('Reverse lens fine molded divider '+str(side),[rear_surface(p,z,.0023) for p,z in reverse],.00045,'Tail optical red','Lights',True)

# Package the exhaust below the sump and through a raised front subframe bridge.
remove_names(['Exhaust front downpipe','Front subframe rear crossmember'])
curve('Exhaust front downpipe',smooth_points([(-1.85,.10,.57),(-1.85,.10,.33),(-1.77,.10,.211),(-1.54,.095,.211),(-1.30,.095,.233)],14),.023,'Exhaust stainless','Underbody')
curve('Front subframe rear crossmember',smooth_points([(-.96,-.44,.248),(-.96,-.23,.248),(-.96,-.14,.351),(-.96,.18,.351),(-.96,.25,.248),(-.96,.44,.248)],12),.034,'Chassis steel','Underbody')
sump=bpy.data.objects['Engine lower oil sump'];sump.location.x-=.15;sump.scale.x=.80
for obj in collection('Underbody').objects:
    if obj.name.startswith('Sump pressed rib'):obj.location.x-=.15;obj.scale.x=.80
bpy.data.objects['Engine oil drain plug'].location.x-=.15
floor=bpy.data.objects['Stamped floorpan with tunnel and rear-seat rise']
def ss(t):t=max(0,min(1,t));return t*t*(3-2*t)
for v in floor.data.vertices:
    w=ss((v.co.x-1.30)/.22)*ss((-v.co.y-.20)/.14)
    v.co.z+=.105*w
floor.data.update()
save()
result={'glass_additional_inset_mm':1.8,'rear_lens_clearance_mm':1.8,'clear_insert_gap_mm':.65,'exhaust_packaging':'sump clearance, raised subframe bridge and muffler floor recess'}
