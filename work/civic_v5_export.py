from pathlib import Path
code=Path(r'work/civic_v4_export.py').read_text()
code=code.replace('2004-Honda-Civic-Coupe-Detail-Revision','2004-Honda-Civic-Coupe-Lights-Mirrors').replace('2004_Honda_Civic_Coupe_Detailed','2004_Honda_Civic_Coupe_Lights_Mirrors').replace('Civic_Detailed_Front.png','Civic_Lights_Mirrors_Front.png').replace('window, rear and underbody detail revision 4','headlight and mirror revision 5')
exec(code,globals())
