from pathlib import Path
exec(Path(r'work/civic_v5_geometry.py').read_text(),globals())
scene=bpy.data.scenes['Civic - Exterior'];bpy.context.window.scene=scene
mat('Mirror silver',(.78,.82,.85),1,.018)
mat('Mirror edge',(.025,.033,.036),.65,.095)
mat('Mirror bezel',(.009,.011,.013),.05,.30)
for o in list(bpy.data.objects):
    if o.name.startswith('OEM mirror '):bpy.data.objects.remove(o,do_unlink=True)
remove_names([n+' '+str(s) for n in ['Mirror mount','Stock mirror molded shell','Mirror reflective glass','Mirror glass gasket'] for s in [-1,1]])

raw=[(.802,.989),(.805,1.045),(.829,1.068),(.911,1.071),(.967,1.056),(.990,1.034),(.986,.993),(.963,.978),(.873,.975),(.819,.980)]
outline=[Vector((p[1],p[2])) for p in smooth_points([(0,y,z) for y,z in raw],9,True)]
center=Vector((.895,1.025))
def back_x(y,z):return -.713-.27*(y-.895)+.06*(z-1.025)

for side in [-1,1]:
    key=str(side)
    # The cap terminates at the same loop as the rear bezel; no boolean cut or crossing sheets.
    loops=[]
    for f,depth in [(.07,-.129),(.25,-.126),(.47,-.118),(.68,-.099),(.84,-.077),(.95,-.049),(1.005,-.019),(1,0)]:
        loops.append([(back_x(p.x,p.y)+depth,side*p.x,p.y) for p in scale_poly(outline,f,center)])
    shell=ring_mesh('OEM mirror painted cap '+key,loops,'Paint',cap_start=True)
    # A clean horizontal material boundary forms the stock black lower shell.
    bm=bmesh.new();bm.from_mesh(shell.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,.991),plane_no=(0,0,1),clear_inner=False,clear_outer=False)
    shell.data.materials.append(material('Mirror bezel'))
    for face in bm.faces:face.material_index=1 if face.calc_center_median().z<.991 else 0
    bm.to_mesh(shell.data);bm.free();shell.data.update()
    loops=[]
    for f,depth in [(1,0),(.995,.003),(.965,.005),(.930,.004),(.898,.001),(.890,-.003),(.890,-.008)]:
        loops.append([(back_x(p.x,p.y)+depth,side*p.x,p.y) for p in scale_poly(outline,f,center)])
    bezel=ring_mesh('OEM mirror rolled rear bezel '+key,loops,'Mirror bezel')
    orient(bezel,(1,0,0))
    glasspoly=scale_poly(outline,.874,center)
    def mirror_co(p):
        u=(p.x-center.x)/.090;v=(p.y-center.y)/.050
        # Convex passenger glass, almost flat driver glass, both seated behind the lip.
        crown=(.0018 if side==1 else .00018)*max(0,1-u*u*.7-v*v*.3)
        return (back_x(p.x,p.y)-.0025+crown,side*p.x,p.y)
    glass=domain_mesh('OEM mirror reflective glass '+key,glasspoly,[],mirror_co,'Mirror silver','Trim',.005,(1,0,0))
    thick(glass,.0013)
    curve('OEM mirror glass cut edge '+key,[mirror_co(p) for p in glasspoly],.0007,'Mirror edge','Trim',True)
    # The flexible socket grows out of the sail and meets the inboard underside of the cap.
    mountloops=[]
    for y,x,z,rx,rz in [(.742,-.782,.970,.038,.019),(.760,-.782,.974,.042,.021),(.783,-.783,.982,.043,.022),(.805,-.786,.989,.040,.022),(.822,-.787,.992,.034,.020)]:
        mountloops.append([(x+rx*cos(2*pi*i/64),side*y,z+rz*sin(2*pi*i/64)) for i in range(64)])
    ring_mesh('OEM mirror folding pedestal '+key,mountloops,'Mirror bezel',cap_start=True,cap_end=True)
    curve('OEM mirror pivot joint '+key,[(-.783+.043*cos(2*pi*i/100),side*.785,.983+.022*sin(2*pi*i/100)) for i in range(100)],.0007,'Panel gaps','Trim',True)
    # Small drain slot belongs to the black lower shell.
    cube('OEM mirror underside drain '+key,(-.749,side*.925,.983),(.014,.004,.001),'Panel gaps',.0006,'Trim')
save()
result={'mirrors_rebuilt':2,'cap_to_bezel':'shared perimeter','glass_to_lip_nominal_mm':4,'saved':bpy.data.filepath}
