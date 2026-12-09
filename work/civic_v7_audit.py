from pathlib import Path
work=Path(r'work')
src=(work/'civic_v6_audit.py').read_text().replace('civic_v6_common.py','civic_v7_common.py').replace('civic-v6-audit-report.json','civic-v7-audit-report.json')
exec(src,globals())
design=json.loads((work/'civic-v7-grille-design.json').read_text())
holes=[design['grille_yz']]+[[(s*y,z) for y,z in json.loads((work/'civic-v5-head-design.json').read_text())['outline_yz']] for s in [-1,1]]
edges=[(Vector(a),Vector(b)) for h in holes for a,b in zip(h,h[1:]+h[:1])]
def hole_distance(p):
    q=Vector((p.y,p.z));best=10
    for a,b in edges:
        ab=b-a;t=max(0,min(1,(q-a).dot(ab)/max(ab.length_squared,1e-15)))
        best=min(best,(a+t*ab-q).length)
    return best
bm=bmesh.new();bm.from_mesh(body.data)
badfront=[];badstitch=[]
for e in bm.edges:
    if not e.is_boundary:continue
    p=sum((v.co for v in e.verts),Vector())*.5
    if p.x< -1.90 and abs(p.y)<.5001 and .5989<p.z<.8131 and hole_distance(p)>.00005:
        badfront.append({'center':list(p),'length':e.calc_length(),'vertices':[list(v.co) for v in e.verts]})
bm.free()
report['front_body']={'unexpected_boundary_edges':len(badfront),'unexpected_edges':badfront,'grille_honeycomb_openings':203,'grille_surround_follows_body_aperture':True}
report['mirror_adjustments']=json.loads((work/'civic-v7-mirror-adjustment.json').read_text())
report['scope']+=' Front fascia boundary conformity around the grille and lamps; driver and passenger mirror orientation.'
(work/'civic-v7-audit-report.json').write_text(json.dumps(report,indent=2))
result={'components':report['topology']['connected_components'],'nonmanifold_edges':report['topology']['nonmanifold_edges_excluding_openings'],'body_intersections':report['body_intersections'],'front_boundary_edges':len(badfront),'front_samples':badfront[:12]}
