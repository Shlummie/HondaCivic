from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Refined')
OUT.mkdir(exist_ok=True)
XF=-1.405;XR=XF+WHEELBASE

def top_at(x):
    return interp([(-LENGTH/2,.795),(-2.05,.825),(-1.70,.851),(-1.405,.887),(-1.0,.933),(-.72,.958),(0,.992),(.70,1.017),(1.33,1.036),(1.62,1.029),(1.94,1.010),(LENGTH/2,.988)],x)

def width_at(x):
    return min(WIDTH/2,interp([(-LENGTH/2,.690),(-2.11,.778),(-1.90,.824),(-1.405,WIDTH/2),(-.85,.837),(0,.833),(.75,.842),(XR,WIDTH/2),(1.7,.835),(2.05,.794),(LENGTH/2,.695)],x))

def body_top(x,y):
    f=abs(y)/width_at(x)
    return top_at(x)-interp([(0,0),(.27,.001),(.48,.006),(.65,.013),(.79,.028),(.895,.047),(.957,.076),(.986,.107),(1,.14)],f)

def front_shape(y,z):
    return interp([(.15,.095),(.24,.025),(.40,.0),(.50,.0),(.61,.018),(.72,.043),(.84,.067),(1.1,.13)],z)+.27*(abs(y)/.847)**2.8

def rear_shape(y,z):
    return interp([(.14,.13),(.24,.04),(.42,0),(.56,.020),(.70,.052),(.90,.056),(1.05,.077)],z)+.245*(abs(y)/.847)**3.2

def front_x(y,z=.48):return -LENGTH/2+front_shape(y,z)
def rear_x(y,z=.78):return LENGTH/2-rear_shape(y,z)

def face_project(co,axis,offset=.002):
    reference=bpy.data.objects['Reference body surface'];co=Vector(co)
    if axis=='front':origin=Vector((-4,co.y,co.z));direction=Vector((1,0,0))
    elif axis=='rear':origin=Vector((4,co.y,co.z));direction=Vector((-1,0,0))
    elif axis=='top':origin=Vector((co.x,co.y,3));direction=Vector((0,0,-1))
    else:
        side=1 if co.y>0 else -1;origin=Vector((co.x,side*3,co.z));direction=Vector((0,-side,0))
    ok,p,n,index=reference.ray_cast(origin,direction)
    return tuple(p-direction*offset) if ok else tuple(co)

def prism_y(name,xz,ya,yb):
    n=len(xz);v=[(x,y,z) for y in [ya,yb] for x,z in xz]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,v,f,None,'Construction',False)

def prism_z(name,xy,za,zb):
    n=len(xy);v=[(x,y,z) for z in [za,zb] for x,y in xy]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,v,f,None,'Construction',False)

def applied_solidify(obj,thickness):
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('Panel wall thickness','SOLIDIFY');mod.thickness=thickness;mod.offset=-1
    bpy.ops.object.modifier_apply(modifier=mod.name)

def roof_height(x):
    return min(HEIGHT,interp([(-1.045,.938),(-.92,1.00),(-.72,1.133),(-.48,1.266),(-.25,1.350),(-.04,1.391),(.19,HEIGHT),(.40,1.389),(.61,1.356),(.82,1.286),(1.06,1.175),(1.31,1.071),(1.55,1.027)],x))

def cabin_project(x,z,side,offset=.001):
    ref=bpy.data.objects['Reference roof envelope']
    hit,p,n,i=ref.ray_cast(Vector((x,side*3,z)),Vector((0,-side,0)))
    if not hit:raise ValueError(f'Cabin projection miss: {x},{z}')
    return tuple(p+Vector((0,side*offset,0)))

def roof_project(x,y,offset=.001):
    ref=bpy.data.objects['Reference roof envelope']
    hit,p,n,i=ref.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
    if not hit:raise ValueError(f'Roof projection miss: {x},{y}')
    return tuple(p+Vector((0,0,offset)))

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe_Refined.blend'))
