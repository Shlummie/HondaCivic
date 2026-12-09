from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Lights-Mirrors')
OUT.mkdir(exist_ok=True)
MODEL_STEM='2004_Honda_Civic_Coupe_Lights_Mirrors'
def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(MODEL_STEM+'.blend')))
