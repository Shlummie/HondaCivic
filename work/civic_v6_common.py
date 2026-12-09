from pathlib import Path
exec(Path(r'work/civic_v5_common.py').read_text(),globals())
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Continuous-Body')
OUT.mkdir(exist_ok=True)
MODEL_STEM='2004_Honda_Civic_Coupe_Continuous_Body'
def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(MODEL_STEM+'.blend')))
