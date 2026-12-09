import bpy,math,json
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
low=bpy.data.objects['LOD0 | Continuous exterior body shell'];source=bpy.data.objects['Continuous exterior body shell']
bpy.ops.object.select_all(action='DESELECT');low.select_set(True);bpy.context.view_layer.objects.active=low
uv=low.data.uv_layers.new(name='BodyNormalUV');low.data.uv_layers.active=uv
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.008,area_weight=.1,correct_aspect=True,scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')
mt=bpy.data.materials['Civic Game / Opaque'].copy();mt.name='Civic Game / Body paint'
low.data.materials.clear();low.data.materials.append(mt)
for f in low.data.polygons:f.material_index=0
image=bpy.data.images.new('Civic Body Normal',width=2048,height=2048,alpha=False)
image.generated_color=(.5,.5,1,1);image.colorspace_settings.name='Non-Color'
node=mt.node_tree.nodes.new('ShaderNodeTexImage');node.image=image;node.name='Baked body surface normals';node.location=(-430,-560)
mt.node_tree.nodes.active=node
hi=source.copy();hi.data=source.data;hi.name='Body normal bake source temporary';scene.collection.objects.link(hi);hi.parent=None;hi.matrix_world=source.matrix_world.copy();hi.hide_render=False;hi.hide_set(False);hi.select_set(True)
scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=16
scene.render.bake.use_selected_to_active=True;scene.render.bake.cage_extrusion=.012;scene.render.bake.max_ray_distance=.035;scene.render.bake.margin=12
scene.render.bake.normal_space='TANGENT';scene.render.bake.use_clear=True
bpy.context.view_layer.objects.active=low
try:
    bpy.ops.object.bake(type='NORMAL')
finally:
    bpy.data.objects.remove(hi,do_unlink=True);scene.render.bake.use_selected_to_active=False
image.filepath_raw=str(OUT/'Textures'/'Civic_Body_Normal.png');image.file_format='PNG';image.save();image.pack()
uvnode=mt.node_tree.nodes.new('ShaderNodeUVMap');uvnode.uv_map='BodyNormalUV';uvnode.location=(-650,-560)
normal=mt.node_tree.nodes.new('ShaderNodeNormalMap');normal.uv_map='BodyNormalUV';normal.location=(-170,-500)
links=mt.node_tree.links;links.new(uvnode.outputs['UV'],node.inputs['Vector']);links.new(node.outputs['Color'],normal.inputs['Color']);links.new(normal.outputs['Normal'],mt.node_tree.nodes.get('Principled BSDF').inputs['Normal'])
low.data.uv_layers.active=low.data.uv_layers['MaterialPaletteUV']
scene.cycles.samples=64
result={'texture':image.filepath_raw,'resolution':[2048,2048],'uv_layer':'BodyNormalUV','material':mt.name}
