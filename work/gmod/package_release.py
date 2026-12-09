import json,hashlib,zipfile,datetime,os
from pathlib import Path

root=Path(__file__).resolve().parents[2]
release=root/'outputs/GMod-Civic'
addon=release/'honda_civic_2004'
gmod=Path(os.environ.get('GMOD_ROOT',r'C:\Program Files (x86)\Steam\steamapps\common\GarrysMod'))
installed=gmod/'garrysmod/addons/honda_civic_2004'
evidence=release/'Verification'
engine=json.loads((evidence/'civic2004_verification.json').read_text())
client=json.loads((evidence/'civic2004_client_verification.json').read_text())
assert engine['status']=='complete' and engine['passed'] and len(engine['checks'])==20
assert all(x['pass'] for x in client['lods'])
assert [x['total'] for x in client['lods']]==[99950,48344,26751]
assert not any(x['error'] for x in client['materials'])
server_clean=json.loads((evidence/'civic2004_teardown.json').read_text())
client_clean=json.loads((evidence/'civic2004_client_teardown.json').read_text())
assert server_clean['input_hook_removed'] and server_clean['test_timer_removed']
assert client_clean['camera_hook_removed'] and client_clean['lod_material_valid']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
entries=[]
for path in sorted(addon.rglob('*')):
    if not path.is_file():continue
    relative=path.relative_to(addon)
    target=installed/relative
    digest=sha(path)
    assert target.is_file() and sha(target)==digest, str(relative)
    entries.append({'path':relative.as_posix(),'bytes':path.stat().st_size,'sha256':digest})
expected={x['path'] for x in entries}
actual={x.relative_to(installed).as_posix() for x in installed.rglob('*') if x.is_file()}
assert expected==actual, {'extra':list(actual-expected),'missing':list(expected-actual)}
source=root/'outputs/2004-Honda-Civic-Coupe-Optimized/2004_Honda_Civic_Coupe_Optimized.blend'
export=json.loads((root/'work/gmod/export-report.json').read_text())
assert sha(source)==export['source_sha256']
material_count=len({x['path'] for x in client['materials']}|{'models/civic2004/body_paint_lod'})
manifest={'built_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'installed':str(installed),'gameplay_checks_passed':20,'materials_valid':material_count,'lods':client['lods'],'test_harness_removed':True,'original_blend_unchanged':True,'original_blend_sha256':sha(source),'files':entries}
(release/'FILE_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
zip_path=release/'Honda_Civic_2004_GMod.zip'
with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for path in sorted(addon.rglob('*')):
        if path.is_file():z.write(path,path.relative_to(release).as_posix())
    z.write(release/'README.md','README.md')
    z.write(release/'FILE_MANIFEST.json','FILE_MANIFEST.json')
    z.write(evidence/'civic2004_parked.jpg','Civic_in_GMod.jpg')
with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None
result={'zip':str(zip_path),'bytes':zip_path.stat().st_size,'sha256':sha(zip_path),'addon_files':len(entries),'installed_files_match':True,'gameplay_checks':20,'lod_checks':3,'materials':material_count,'original_model_unchanged':True}
(release/'RELEASE_CHECK.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
