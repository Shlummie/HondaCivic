import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get();cache={}
def tree(name):
    if name not in cache:
        o=bpy.data.objects[name];e=o.evaluated_get(dg);m=e.to_mesh()
        vertices=[o.matrix_world@v.co for v in m.vertices]
        cache[name]=BVHTree.FromPolygons(vertices,[list(p.vertices) for p in m.polygons],epsilon=0)
        e.to_mesh_clear()
    return cache[name]
pairs=[]
roof='Continuous roof and A B C pillar shell'
glass=['Front windshield','Rear heated glass','Door side glass -1','Door side glass 1','Coupe rear quarter glass -1','Coupe rear quarter glass 1']
for name in glass:
    pairs.append((roof,name))
    pairs.append(('Formed body shell',name))
for o in bpy.data.collections['Civic.Interior'].objects:
    if o.type not in {'MESH','CURVE','FONT'}:continue
    for skin in [roof]+glass:pairs.append((skin,o.name))
for side in [-1,1]:
    pairs.append(('Formed body shell','Facelift molded clear headlight cover '+str(side)))
    pairs.append(('Formed body shell','Tail lamp red outer cover '+str(side)))
    pairs.append(('Stock mirror molded shell '+str(side),'Mirror reflective glass '+str(side)))
    pairs.append(('Door side glass '+str(side),'Coupe rear quarter glass '+str(side)))
    for o in bpy.data.collections['Civic.Lights'].objects:
        if not any(o.name.startswith(p) for p in ['Main halogen','Inner high beam','Amber indicator','Amber lens','Upper stop','Lower signal','Clear reverse','Tail lamp optical']):continue
        if not (' '+str(side)) in o.name:continue
        lens=('Facelift molded clear headlight cover ' if any(o.name.startswith(p) for p in ['Main halogen','Inner high beam','Amber']) else 'Tail lamp red outer cover ')+str(side)
        pairs.append((lens,o.name))
for label in ['FL','FR','RL','RR']:
    wheel=bpy.data.objects['Wheel '+label+' - 15 inch assembly']
    for o in wheel.children_recursive:
        if o.type=='MESH' and 'tire' in o.name.lower():pairs.append(('Formed body shell',o.name))
report=[]
for a,b in pairs:
    overlaps=tree(a).overlap(tree(b))
    if overlaps:report.append({'a':a,'b':b,'triangle_pairs':len(overlaps)})
payload={'tested_pairs':len(pairs),'intersections':report}
Path(r'work/civic-red-overlap-probe.json').write_text(json.dumps(payload,indent=2))
result=payload
