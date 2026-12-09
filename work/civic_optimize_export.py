import bpy,json,math,numpy as np
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
work=Path(r'work')
levels=[]
for level in [0,1,2]:
    scene=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=scene
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)]
    objects=[root]+list(root.children_recursive);meshes=[o for o in objects if o.type=='MESH']
    lo=np.array([math.inf]*3);hi=-lo;triangles=0;vertices=0
    for o in meshes:
        m=o.data;m.calc_loop_triangles();triangles+=len(m.loop_triangles);vertices+=len(m.vertices)
        arr=np.empty(len(m.vertices)*3,dtype=np.float64);m.vertices.foreach_get('co',arr);arr=arr.reshape((-1,3));matrix=np.array(o.matrix_world);arr=arr@matrix[:3,:3].T+matrix[:3,3]
        assert np.isfinite(arr).all();lo=np.minimum(lo,arr.min(axis=0));hi=np.maximum(hi,arr.max(axis=0))
    root['triangle_count']=triangles;root['mesh_count']=len(meshes);root['material_primitive_count']=sum(len(o.data.materials) for o in meshes)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=root
    file=OUT/('2004_Honda_Civic_Coupe_LOD'+str(level)+'.glb')
    status=bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,use_active_scene=True,export_apply=False,export_cameras=False,export_lights=False,export_extras=True,export_yup=True,export_animations=False,export_texcoords=True,export_normals=True,export_tangents=True)
    assert status=={'FINISHED'} and file.exists()
    levels.append({'level':level,'file':file.name,'triangles':triangles,'vertices':vertices,'mesh_objects':len(meshes),'objects_including_root_and_wheel_pivots':len(objects),'bytes':file.stat().st_size,'bounds_min':lo.tolist(),'bounds_max':hi.tolist(),'body_dimensions_m':(hi-lo).tolist()})
    (work/'civic-optimize-export-progress.json').write_text(json.dumps(levels,indent=2))
report={'source':{'file':'2004_Honda_Civic_Coupe_Grille_Mirrors.blend','triangles':1410095,'mesh_objects':619,'glb_bytes':31638740},'optimized':{'levels':levels,'LOD0_triangle_reduction_percent':100*(1-levels[0]['triangles']/1410095),'LOD0_mesh_reduction_percent':100*(1-levels[0]['mesh_objects']/619),'materials':3,'material_primitives_per_LOD':11,'normal_bake_resolution':[2048,2048],'palette_texture_resolution':[512,512]},'body_validation':json.loads((work/'civic-optimize-audit.json').read_text()),'render_validation':'Front, rear, grille and mirror comparison renders inspected during construction. Final packaged preview checked after batching.','notes':['LOD0 retains exact body aperture boundary vertices. High-to-low body distances are sampled, not a guaranteed continuous Hausdorff bound.','MaterialPaletteUV stores compact PBR color and surface-property lookup coordinates; BodyNormalUV stores the body normal bake. These are not hand-authored painting UVs or a lightmap unwrap.','Microscopic lettering, rotor rings, repeated optical rings and small boot folds are omitted; primary cabin and underbody shapes remain.','Independent wheel pivots are centered at the original wheel centers. Calipers and wheel wells are static.','Use one LOD at a time. Configure distance switching and collision in the target engine.']}
(OUT/'OPTIMIZATION_REPORT.json').write_text(json.dumps(report,indent=2))
bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD0']
notes=bpy.data.texts.get('Civic Optimized Model Notes') or bpy.data.texts.new('Civic Optimized Model Notes');notes.clear();notes.write((OUT/'README.md').read_text())
assert bpy.data.objects.get('Continuous exterior body shell') is None
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_Coupe_Optimized.blend'),compress=True)
result={'levels':levels,'triangle_reduction_percent':report['optimized']['LOD0_triangle_reduction_percent'],'blend':str(OUT/'2004_Honda_Civic_Coupe_Optimized.blend')}
