from pathlib import Path
code=Path(r'work/civic_v4_verify.py').read_text()
code=code.replace('2004-Honda-Civic-Coupe-Detail-Revision','2004-Honda-Civic-Coupe-Lights-Mirrors').replace('2004_Honda_Civic_Coupe_Detailed','2004_Honda_Civic_Coupe_Lights_Mirrors')
exec(code,globals())
