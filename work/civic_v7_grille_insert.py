from pathlib import Path
exec(Path(r'work/civic_v7_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
work=Path(r'work')
design=json.loads((work/'civic-v7-grille-design.json').read_text());outline=[Vector(p) for p in design['grille_yz']]
for o in list(root.children_recursive):
    if o.name.startswith(('OEM upper grille','Upper grille fine edge','Front Honda emblem')):bpy.data.objects.remove(o,do_unlink=True)
ref=bpy.data.objects['Reference body surface'];ref.data.calc_loop_triangles()
tree=BVHTree.FromPolygons([v.co.copy() for v in ref.data.vertices],[tuple(t.vertices) for t in ref.data.loop_triangles],all_triangles=True)
def surface(p,depth):
    q,n,i,d=tree.ray_cast(Vector((-4,p.x,p.y)),Vector((1,0,0)),3)
    assert q is not None
    return (q.x+depth,p.x,p.y)
def inset(poly,d):
    out=[]
    for i,p in enumerate(poly):
        a=(p-poly[i-1]).normalized();b=(poly[(i+1)%len(poly)]-p).normalized()
        na=Vector((-a.y,a.x));nb=Vector((-b.y,b.x));n=(na+nb).normalized()
        out.append(p+n*(d/max(.15,n.dot(na))))
    return out
mat('Grille molded graphite',(.009,.012,.015),0,.45)
mat('Grille satin perimeter',(.012,.014,.016),.02,.34)
# Fitted rolled injection-molded surround, recessed from the painted aperture.
frame=ring_mesh('OEM upper grille fitted surround',[[surface(p,d) for p in inset(outline,w)] for w,d in [(0,.0006),(.0012,-.0003),(.0035,.0003),(.0075,.005),(.010,.019),(.010,.034)]],'Grille satin perimeter','Trim')
orient(frame,(-1,0,0))
outer=inset(outline,.010)
clipboundary=inset(outline,.0113)
from mathutils.geometry import convex_hull_2d
clipboundary=[clipboundary[i] for i in convex_hull_2d(clipboundary)]
if sum(a.x*b.y-a.y*b.x for a,b in zip(clipboundary,clipboundary[1:]+clipboundary[:1]))<0:clipboundary.reverse()
def clip(subject,bound):
    points=list(subject)
    for a,b in zip(bound,bound[1:]+bound[:1]):
        if not points:break
        ab=b-a
        def dist(p):return ab.x*(p.y-a.y)-ab.y*(p.x-a.x)
        out=[];prev=points[-1];dp=dist(prev)
        for cur in points:
            dc=dist(cur)
            if (dc>=0)!=(dp>=0):out.append(prev+(cur-prev)*(dp/(dp-dc)))
            if dc>=0:out.append(cur)
            prev=cur;dp=dc
        points=out
    return points
holes=[]
for col in range(-18,19):
    for row in range(-7,8):
        yc=.024*col;zc=.686+math.sqrt(3)*.009*(row+.5*(col%2))
        h=[Vector((yc+.016*cos(k*pi/3),zc+.009*sin(k*pi/3))) for k in range(6)]
        h=clip(inset(h,.00072),clipboundary)
        if len(h)>=3:
            area=abs(sum(a.x*b.y-a.y*b.x for a,b in zip(h,h[1:]+h[:1]))*.5)
            if area>.000009 and all(inpoly(p,outer) for p in h):holes.append(h)
assert len(holes)>120,('Missing honeycomb cells',len(holes))
web=domain_mesh('OEM upper grille molded honeycomb',outer,holes,lambda p:surface(p,.027),'Grille molded graphite','Trim',.008)
thick(web,.005)
web['construction']='Single connected molded web with clipped horizontal hexagonal openings.'
shadow=domain_mesh('OEM upper grille recessed backing',inset(outline,.003),[],lambda p:surface(p,.082),'Grille matte','Trim',.018)
orient(shadow,(-1,0,0))
# The emblem is mounted on a shallow black pad and attached to the web.
center=Vector((0,.683));width=.099;height=.079
shape=[(-.47,-.36),(-.5,.32),(-.36,.47),(.36,.47),(.5,.32),(.47,-.36),(.31,-.47),(-.31,-.47)]
badge=[Vector((p[1],p[2])) for p in smooth_points([(0,u*width,.683+v*height) for u,v in reversed(shape)],7,True)]
badge_x=surface(center,.014)[0]
pad=domain_mesh('Front Honda emblem mounting pad',badge,[],lambda p:(badge_x+.004,p.x,p.y),'Black trim','Trim',.008)
thick(pad,.014)
emblem('Front Honda emblem',(badge_x,0,.683),width,height,(-1,0,0),(0,-1,0))
root['revision']=7
root['revision_description']='Fitted factory-style upper grille and inward-facing side mirrors.'
save()
design.update(honeycomb_openings=len(holes),honeycomb_vertices=len(web.data.vertices),honeycomb_faces=len(web.data.polygons),emblem_width_m=width,emblem_height_m=height)
(work/'civic-v7-grille-design.json').write_text(json.dumps(design,indent=2))
result={'honeycomb_openings':len(holes),'honeycomb_faces':len(web.data.polygons),'file':bpy.data.filepath}
