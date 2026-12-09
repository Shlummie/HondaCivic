import bpy
from pathlib import Path
s=bpy.data.scenes['Civic - Exterior'];bpy.context.window.scene=s
s.camera=bpy.data.objects['Camera - Body C pillar']
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=96;s.cycles.use_denoising=True
s.render.resolution_x=1300;s.render.resolution_y=1050;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.filepath=r'work/Civic_v6_C_Pillar_Check.png'
bpy.ops.render.render(write_still=True)
result={'render':s.render.filepath}
