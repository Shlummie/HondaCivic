from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
names=['Front windshield','Rear heated glass','Door side glass -1','Door side glass 1','Coupe rear quarter glass -1','Coupe rear quarter glass 1']
names += ['Facelift molded clear headlight cover '+str(s) for s in [-1,1]]
names += ['Tail lamp red outer cover '+str(s) for s in [-1,1]]
for name in names:
    obj=bpy.data.objects[name]
    mod=obj.modifiers.get('Separate glass face and cut-edge normals') or obj.modifiers.new('Separate glass face and cut-edge normals','EDGE_SPLIT')
    mod.split_angle=math.radians(25);mod.use_edge_angle=True;mod.use_edge_sharp=False
scene=bpy.context.scene
scene.cycles.caustics_reflective=False;scene.cycles.caustics_refractive=False
scene.cycles.sample_clamp_indirect=3
save()
result={'glass_face_normals_separated_from_thin_edges':names}
