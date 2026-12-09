import bpy,re,json
from pathlib import Path
work=Path(r'work')
root=bpy.data.objects['Civic 2004 - Optimized LOD0'];removed=[];reduced=[]
for o in list(root.children_recursive):
    if o.type!='MESH':continue
    n=o['source_name']
    if re.search(r'Tire .*embossing|Rotor friction ring|rear bulb carrier|prismatic ring|CV boot .* fold|Molded sidewall ring.*0.214',n):
        o.data.calc_loop_triangles();removed.append({'name':n,'triangles':len(o.data.loop_triangles)})
        bpy.data.objects.remove(o,do_unlink=True);continue
    if o['source_category'] in ['Civic.Underbody','Civic.Interior'] and not n.startswith(('Stamped floorpan','Steering wheel')):
        o.data.calc_loop_triangles();old=len(o.data.loop_triangles)
        if old>24:
            mod=o.modifiers.new('Secondary geometry budget','DECIMATE');mod.ratio=.58;mod.use_collapse_triangulate=True
            bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
            o.data.calc_loop_triangles();reduced.append({'name':n,'before':old,'after':len(o.data.loop_triangles)})
triangles=0
for o in root.children_recursive:
    if o.type=='MESH':o.data.calc_loop_triangles();triangles+=len(o.data.loop_triangles)
result={'triangles':triangles,'omitted_microdetails':len(removed),'microdetail_triangle_savings':sum(o['triangles'] for o in removed),'secondary_triangle_savings':sum(o['before']-o['after'] for o in reduced)}
(work/'civic-optimize-detail-report.json').write_text(json.dumps({'summary':result,'omitted':removed,'reduced':reduced},indent=2))
