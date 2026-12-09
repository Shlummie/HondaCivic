import bpy
from pathlib import Path
body=bpy.data.objects['Continuous exterior body shell']
before=set(bpy.data.objects)
with bpy.data.libraries.load(r'work/civic-v7-source.blend',link=False) as (a,b):
    b.objects=['Continuous exterior body shell']
loaded=b.objects[0]
body.data=loaded.data.copy()
for o in set(bpy.data.objects)-before:bpy.data.objects.remove(o,do_unlink=True)
if 'v7_grille_aperture' in body:del body['v7_grille_aperture']
result={'restored_body_vertices':len(body.data.vertices),'body_faces':len(body.data.polygons)}
