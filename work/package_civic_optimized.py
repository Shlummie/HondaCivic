import json,hashlib,zipfile,shutil,datetime
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'outputs'/'2004-Honda-Civic-Coupe-Optimized'
work=root/'work'
report=json.loads((out/'OPTIMIZATION_REPORT.json').read_text())
report['render_validation']={'status':'passed','views':['front three quarter','rear three quarter','grille detail','medium-distance LOD','far-distance LOD','LOD0 GLB reimport front'],'checks':'Inspected body fit, transparent windows and headlamp lenses, rear parcel shelf clearance, and lower grille after optimization.'}
report['final_fit_corrections']=json.loads((work/'civic-optimize-final-fit-corrections.json').read_text())
report['notes'].append('Distance LODs retain the LOD0 window meshes to avoid refraction artifacts from reducing thin paired glass surfaces.')
report['notes'].append('Body validation was recorded before mesh batching. Final changes after that audit affect the parcel shelf, tire tread, distance glazing and texture channel encoding, not the LOD0 body surface.')
report['blender_file']={'file':'2004_Honda_Civic_Coupe_Optimized.blend','bytes':(out/'2004_Honda_Civic_Coupe_Optimized.blend').stat().st_size,'packed_texture_count':5,'default_scene':'Civic - Optimized LOD0'}
report['optimized']['LOD0_glb_size_reduction_percent']=100*(1-report['optimized']['levels'][0]['bytes']/report['source']['glb_bytes'])
source=root/'outputs'/'2004-Honda-Civic-Coupe-Grille-Mirrors'/'2004_Honda_Civic_Coupe_Grille_Mirrors.blend'
report['source']['bytes']=source.stat().st_size
report['source']['last_modified_utc']=datetime.datetime.fromtimestamp(source.stat().st_mtime,datetime.timezone.utc).isoformat()
(out/'OPTIMIZATION_REPORT.json').write_text(json.dumps(report,indent=2))
shutil.copy2(work/'Civic_Optimized_GLB_Check.png',out/'Civic_Optimized_GLB_Verified.png')
backup=out/'2004_Honda_Civic_Coupe_Optimized.blend1'
if backup.exists():
    target=work/'civic-optimized-before-final-save.blend'
    if target.exists():target=work/('civic-optimized-before-final-save-'+datetime.datetime.now().strftime('%H%M%S')+'.blend')
    backup.replace(target)
files=sorted(p for p in out.rglob('*') if p.is_file() and p.suffix not in ['.blend1','.zip'] and p.name!='FILE_MANIFEST.json')
assert sum(p.suffix=='.blend' for p in files)==1 and sum(p.suffix=='.glb' for p in files)==3
assert len(list((out/'Textures').glob('*.png')))==5
manifest=[]
for p in files:manifest.append({'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest_file=out/'FILE_MANIFEST.json';manifest_file.write_text(json.dumps(manifest,indent=2));files.append(manifest_file)
package=root/'outputs'/'2004_Honda_Civic_Coupe_Optimized_Package.zip'
with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,arcname='2004-Honda-Civic-Coupe-Optimized/'+p.relative_to(out).as_posix())
with zipfile.ZipFile(package) as z:assert z.testzip() is None
print(json.dumps({'package':str(package),'package_bytes':package.stat().st_size,'files':len(files),'blend_bytes':report['blender_file']['bytes'],'source_last_modified_utc':report['source']['last_modified_utc'],'triangles':[r['triangles'] for r in report['optimized']['levels']],'main_glb_bytes':report['optimized']['levels'][0]['bytes']},indent=2))
