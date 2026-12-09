import bpy
from pathlib import Path
result={'filepath':bpy.data.filepath,'unified_body_exists':bpy.data.objects.get('Continuous exterior body shell') is not None,'old_roof_exists':bpy.data.objects.get('Continuous roof and A B C pillar shell') is not None,'build_report_exists':Path(r'work/civic-v6-build-report.json').exists(),'body_objects':[(o.name,len(o.data.vertices),len(o.data.polygons)) for o in bpy.data.collections['Civic.Body'].objects if o.type=='MESH']}
