import bpy
from pathlib import Path
bpy.context.scene['inspect_underbody']=True
exec(Path(r'work/civic_v4_view_setup.py').read_text(),globals())
