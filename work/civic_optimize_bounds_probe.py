import bpy,json,numpy as np
from pathlib import Path
work=Path(r'work')
profile={o['name']:o for o in json.loads((work/'civic-optimize-inspection.json').read_text())['objects']}
before={k:set(getattr(bpy.data,k)) for k in ['objects','meshes','materials','collections','images','node_groups']};original=bpy.context.window.scene
sc=bpy.data.scenes.new('Temporary source part bounds inspection');bpy.context.window.scene=sc
try:
    with bpy.data.libraries.load(str(work/'civic-optimized-final-unmerged.blend'),link=False) as (a,b):b.objects=[n for n in a.objects if n.startswith('LOD0 |')]
    for o in b.objects:sc.collection.objects.link(o)
    bpy.context.view_layer.update();rows=[]
    for o in b.objects:
        n=o['source_name'];s=profile[n];arr=np.array([o.matrix_world@v.co for v in o.data.vertices])
        lo=arr.min(axis=0);hi=arr.max(axis=0)
        excess=max(float((np.array(s['bounds_min'])-lo).max()),float((hi-np.array(s['bounds_max'])).max()))
        if excess>.003:
            rows.append({'name':n,'excess_m':excess,'original_min':s['bounds_min'],'original_max':s['bounds_max'],'optimized_min':lo.tolist(),'optimized_max':hi.tolist(),'category':s['collections'][0]})
    rows.sort(key=lambda r:-r['excess_m'])
    (work/'civic-optimize-part-bound-excess.json').write_text(json.dumps(rows,indent=2))
finally:
    bpy.context.window.scene=original
    for o in set(bpy.data.objects)-before['objects']:bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.scenes.remove(sc)
    for kind in ['collections','meshes','materials','node_groups','images']:
        data=getattr(bpy.data,kind)
        for block in set(data)-before[kind]:
            if block.users==0:data.remove(block)
result={'expanded_parts':rows}
