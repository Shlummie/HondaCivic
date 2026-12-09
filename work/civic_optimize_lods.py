import bpy,json,math,re
from pathlib import Path
work=Path(r'work')
source_scene=bpy.data.scenes['Civic - Optimized LOD0'];base_root=bpy.data.objects['Civic 2004 - Optimized LOD0']
source_parts=[o for o in base_root.children_recursive if o.type=='MESH']
bpy.data.libraries.write(str(work/'civic-optimized-final-unmerged.blend'),{source_scene},fake_user=True,compress=True)
levels=[]
for level,ratio in [(1,.44),(2,.18)]:
    scene=source_scene.copy();scene.name='Civic - Optimized LOD'+str(level)
    for c in list(scene.collection.children):
        if c.name!='Civic.Studio':scene.collection.children.unlink(c)
    col=bpy.data.collections.new('Civic.Optimized.LOD'+str(level));scene.collection.children.link(col)
    root=base_root.copy();root.name='Civic 2004 - Optimized LOD'+str(level);col.objects.link(root);root['lod_level']=level
    wheels={}
    for wid in ['FL','FR','RL','RR']:
        o=bpy.data.objects['LOD0 - Wheel '+wid].copy();o.name='LOD'+str(level)+' - Wheel '+wid;col.objects.link(o);o.parent=root;wheels[wid]=o
    bpy.context.window.scene=scene;total=0;omitted=[]
    for src in source_parts:
        n=src['source_name'];cat=src['source_category']
        omit=(level==2 and (cat=='Civic.Interior' and not any(t in n for t in ['seat','bench','Dashboard','Steering']) or re.search(r'bolt|screw|drain|clip|piping|optical flute|demister|Honda emblem H|mirror underside',n,re.I)))
        if level==2 and cat=='Civic.Underbody' and not any(t in n.lower() for t in ['floorpan','wheelhouse','muffler','exhaust pipe','fuel tank','spare-wheel','lower oil sump']):omit=True
        if omit:omitted.append(n);continue
        o=src.copy();o.data=src.data.copy();o.name='LOD'+str(level)+' | '+n;col.objects.link(o)
        mw=o.matrix_world.copy();wid=re.search(r'\b(FL|FR|RL|RR)\b',n);o.parent=wheels[wid.group(1)] if wid else root;o.matrix_world=mw
        o.data.calc_loop_triangles();before=len(o.data.loop_triangles)
        # Detailed normal baking is reserved for the close-distance body.
        for i,mt in enumerate(o.data.materials):
            if mt and mt.name=='Civic Game / Body paint':o.data.materials[i]=bpy.data.materials['Civic Game / Opaque']
        target=max(8,int(before*ratio))
        if n=='Continuous exterior body shell':target=11000 if level==1 else 5000
        if n.startswith('OEM mirror painted cap'):target=260 if level==1 else 100
        if before>target:
            mod=o.modifiers.new('Distance LOD reduction','DECIMATE');mod.ratio=target/before;mod.use_collapse_triangulate=True
            bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
        uv=o.data.uv_layers.get('MaterialPaletteUV')
        if uv:
            for f in o.data.polygons:
                centers=[(min(7,max(0,int(uv.data[li].uv.x*8))),min(7,max(0,int(uv.data[li].uv.y*8)))) for li in f.loop_indices]
                tx,ty=max(set(centers),key=centers.count)
                for j,li in enumerate(f.loop_indices):
                    a=2*math.pi*j/len(f.loop_indices);uv.data[li].uv=((tx+.5+.2*math.cos(a))/8,(ty+.5+.2*math.sin(a))/8)
        o.data.calc_loop_triangles();total+=len(o.data.loop_triangles)
    levels.append({'level':level,'scene':scene.name,'triangles':total,'omitted_tiny_parts':len(omitted)})
    (work/'civic-optimize-lod-progress.json').write_text(json.dumps(levels))
bpy.context.window.scene=source_scene
result={'levels':levels}
