import json,struct
from pathlib import Path
p=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized/2004_Honda_Civic_Coupe_LOD0.glb')
b=p.read_bytes();n,k=struct.unpack_from('<II',b,12);j=json.loads(b[20:20+n])
print(json.dumps({k:j.get(k) for k in ['materials','textures','images','samplers']},indent=2))
print(json.dumps([(m['name'],[(p['material'],p['attributes']) for p in m['primitives']]) for m in j['meshes']],indent=2))
