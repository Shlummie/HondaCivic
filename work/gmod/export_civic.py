"""Export the preserved Blender asset as a self-contained Source vehicle."""
import bpy, json, math, struct, re, hashlib
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work/gmod'
SRC = WORK / 'source'
ADDON = ROOT / 'outputs/GMod-Civic/honda_civic_2004'
MAT = ADDON / 'materials/models/civic2004'
for p in (SRC, MAT, ADDON/'models/civic2004', WORK/'game'):
    p.mkdir(parents=True, exist_ok=True)
SCALE=39.37007874015748
ROT=Matrix(((0,1,0),(-1,0,0),(0,0,1)))
palette=json.loads((ROOT/'outputs/2004-Honda-Civic-Coupe-Optimized/MATERIAL_PALETTE.json').read_text())['entries']
report={'source_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(), 'levels':[], 'materials':[]}
wheel_names=['fl','fr','rl','rr']
scene0=bpy.data.scenes['Civic - Optimized LOD0']
centers={n:ROT@scene0.objects['LOD0 - Wheel '+n.upper()].matrix_world.translation*SCALE for n in wheel_names}
bones=[('chassis',-1,Vector((0,0,0)))]
bone_ids={}
for n in wheel_names:
    sid=len(bones);bones.append(('suspension_'+n,0,centers[n]))
    tid=len(bones);bones.append(('steer_'+n,sid,Vector((0,0,0))))
    wid=len(bones);bones.append(('wheel_'+n,tid,Vector((0,0,0))))
    bone_ids[n]=(sid,tid,wid)

def header():
    return 'version 1\nnodes\n'+''.join(f'{i} "{n}" {p}\n' for i,(n,p,v) in enumerate(bones))+'end\n'

def pose(t=0, changes=None):
    changes=changes or {}
    out=f'time {t}\n'
    for i,(n,parent,pos) in enumerate(bones):
        offset,rotation=changes.get(i,((0,0,0),(0,0,0)))
        p=pos+Vector(offset)
        out+=f'{i} {p.x:.8f} {p.y:.8f} {p.z:.8f} '+' '.join(f'{x:.8f}' for x in rotation)+'\n'
    return out

def animation(name, frames):
    (SRC/(name+'.smd')).write_text(header()+'skeleton\n'+''.join(pose(t,c) for t,c in enumerate(frames))+'end\n')

def write_vtf(path, width,height,rgba, normal=False):
    # VTF stores RGBA8888 mip levels from smallest to largest.
    import numpy as np
    pixels=np.frombuffer(rgba,dtype=np.uint8).reshape(height,width,4)
    mips=[pixels.tobytes()]
    while pixels.shape[0]>1 and pixels.shape[1]>1:
        hh,ww=pixels.shape[:2]
        pixels=pixels.reshape(hh//2,2,ww//2,2,4).mean(axis=(1,3)).round().astype('uint8')
        mips.append(pixels.tobytes())
    h=bytearray(80)
    alpha=any(rgba[i]<255 for i in range(3,len(rgba),4))
    struct.pack_into('<4sIIIHHIHH',h,0,b'VTF\0',7,2,80,width,height,(0x80 if normal else 0)|(0x2000 if alpha else 0),1,0)
    struct.pack_into('<3f',h,32,0.5,0.5,0.5)
    struct.pack_into('<fIBI',h,48,1.0,0,len(mips),0xFFFFFFFF)
    struct.pack_into('<BBH',h,61,0,0,1)
    path.write_bytes(h+b''.join(reversed(mips)))

def srgb(v): return 12.92*v if v<=.0031308 else 1.055*(v**(1/2.4))-.055
def image_vtf(name, image, normal=False):
    import numpy as np
    w,h=image.size
    a=np.asarray(image.pixels[:],dtype=np.float32).reshape(h,w,4)
    if normal:
        # Blender tangent normal maps are OpenGL; Source uses the opposite green direction.
        a[:,:,1]=1-a[:,:,1]
    elif image.colorspace_settings.name=='sRGB':
        a[:,:,:3]=np.where(a[:,:,:3]<=.0031308,12.92*a[:,:,:3],1.055*np.maximum(a[:,:,:3],0)**(1/2.4)-.055)
    data=(np.clip(a[::-1],0,1)*255+.5).astype('uint8').tobytes()
    write_vtf(MAT/(name+'.vtf'),w,h,data,normal)

image_vtf('palette',bpy.data.images['Civic_BaseColor.png'])
image_vtf('body_normal',bpy.data.images['Civic Body Normal'],True)
material_names=[]
for i,p in enumerate(palette):
    name=f'p{i:02d}_'+re.sub('[^a-z0-9]+','_',p['material'].lower().replace('civic / ','' )).strip('_')
    material_names.append(name)
    rough=p['roughness']; metal=p['metallic']; trans=p['transmission']; coat=p['coat']
    alpha=1
    if trans>.001:
        alpha=.17 if 'Window' in p['material'] else .28 if 'clear' in p['material'].lower() or 'glass' in p['material'].lower() else .6
    rgba=bytes([round(srgb(c)*255) for c in p['base'][:3]]+[round(alpha*255)])
    write_vtf(MAT/(name+'.vtf'),4,4,rgba*16)
    lines=['"VertexLitGeneric"','{',f'    "$basetexture" "models/civic2004/{name}"','    "$model" "1"']
    if rough<.75:
        exponent=max(5,min(180,2/max(.04,rough)**2-2))
        lines += ['    "$phong" "1"',f'    "$phongexponent" "{exponent:.2f}"',f'    "$phongboost" "{.25+metal*.55+coat*.35:.3f}"','    "$phongfresnelranges" "[0.1 0.45 1]"']
    if metal>.5 or coat>.3 or trans>.01:
        tint=.06+metal*.24+coat*.08 if trans<.01 else .08
        lines += ['    "$envmap" "env_cubemap"',f'    "$envmaptint" "[{tint:.3f} {tint:.3f} {tint:.3f}]"','    "$envmapfresnel" "1"']
    if trans>.001:
        lines += ['    "$translucent" "1"','    "$nocull" "1"']
    (MAT/(name+'.vmt')).write_text('\n'.join(lines+['}'])+'\n')
    report['materials'].append({'name':name,'source':p['material']})

used=set()
body_palette=None
def export_mesh(ob,level):
    global body_palette
    mesh=ob.data
    mesh.calc_loop_triangles()
    nmat=ROT@ob.matrix_world.to_3x3().inverted().transposed()
    matworld=ob.matrix_world
    uv=mesh.uv_layers['MaterialPaletteUV'].data
    bump=mesh.uv_layers.get('BodyNormalUV')
    wheel=next((n for n in wheel_names if ob.parent and ob.parent.name.endswith('Wheel '+n.upper())),None)
    bone=bone_ids[wheel][2] if wheel else 0
    filename=f'lod{level}_'+re.sub('[^a-z0-9]+','_',ob.name.split(' - ',1)[1].lower()).strip('_')
    out=[header(),'skeleton\n',pose(),'end\ntriangles\n']
    for tri in mesh.loop_triangles:
        puv=uv[tri.loops[0]].uv
        ix=min(len(palette)-1,max(0,int(puv.x*8)+int(puv.y*8)*8))
        name=material_names[ix]
        if ob.name.endswith(' - Body'):
            body_palette=ix
            name='body_paint'
        used.add(name)
        out.append(name+'\n')
        for li in tri.loops:
            loop=mesh.loops[li]
            pos=ROT@(matworld@mesh.vertices[loop.vertex_index].co)*SCALE
            normal=(nmat@mesh.corner_normals[li].vector).normalized()
            u=(bump.data[li].uv if bump and level==0 else uv[li].uv)
            out.append(f'{bone} {pos.x:.7f} {pos.y:.7f} {pos.z:.7f} {normal.x:.7f} {normal.y:.7f} {normal.z:.7f} {u.x:.7f} {u.y:.7f}\n')
    out.append('end\n')
    (SRC/(filename+'.smd')).write_text(''.join(out))
    return filename,len(mesh.loop_triangles)

lod_files=[]
for level in range(3):
    scene=bpy.data.scenes[f'Civic - Optimized LOD{level}']
    files=[]
    for ob in scene.objects:
        if ob.type=='MESH' and ob.name.startswith(f'LOD{level} - '):
            filename,count=export_mesh(ob,level);files.append(filename)
            report['levels'].append({'level':level,'object':ob.name,'triangles':count,'smd':filename})
    lod_files.append(files)

p=palette[body_palette]
color=bytes([round(srgb(c)*255) for c in p['base'][:3]]+[255])
write_vtf(MAT/'body_color.vtf',4,4,color*16)
(MAT/'body_paint.vmt').write_text('''"VertexLitGeneric"
{
    "$basetexture" "models/civic2004/body_color"
    "$bumpmap" "models/civic2004/body_normal"
    "$model" "1"
    "$phong" "1"
    "$phongexponent" "65"
    "$phongboost" "0.8"
    "$phongfresnelranges" "[0.2 0.6 1]"
    "$envmap" "env_cubemap"
    "$envmaptint" "[0.12 0.12 0.12]"
    "$envmapfresnel" "1"
}
''')
(MAT/'body_paint_lod.vmt').write_text('''"VertexLitGeneric"
{
    "$basetexture" "models/civic2004/body_color"
    "$model" "1"
    "$phong" "1"
    "$phongexponent" "65"
    "$phongboost" "0.8"
    "$phongfresnelranges" "[0.2 0.6 1]"
    "$envmap" "env_cubemap"
    "$envmaptint" "[0.12 0.12 0.12]"
    "$envmapfresnel" "1"
}
''')
animation('idle',[{}])
for n,(s,t,w) in bone_ids.items():
    animation('height_'+n,[{s:((0,0,-5.5),(0,0,0))}])
    animation('spin_'+n,[{w:((0,0,0),(math.radians(i*30),0,0))} for i in range(13)])
for name,a in [('left',32),('right',-32)]:
    animation('steer_'+name,[{bone_ids[n][1]:((0,0,0),(0,0,math.radians(a))) for n in ('fl','fr')}])

# Three closed convex chassis hulls; wheels are independent engine physics objects.
coll=[header(),'skeleton\n',pose(),'end\ntriangles\n']
def box(x0,x1,y0,y1,z0,z1,top=None,material=None):
    verts=[Vector(v) for v in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
           (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
    if top:
        tx0,tx1,ty0,ty1=top
        verts[4:]=[Vector(v) for v in [(tx0,ty0,z1),(tx1,ty0,z1),(tx1,ty1,z1),(tx0,ty1,z1)]]
    for q in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        for ids in [(q[0],q[1],q[2]),(q[0],q[2],q[3])]:
            a,b,c=[verts[i] for i in ids];normal=(b-a).cross(c-a).normalized()
            coll.append((material or material_names[2])+'\n')
            center=sum(verts,Vector())/8
            # Shared vertex normals keep each closed hull connected in studiomdl.
            for v in (a,b,c):
                smooth=(v-center).normalized()
                coll.append('0 '+' '.join(f'{x:.5f}' for x in (*v,*smooth,0,0))+'\n')
box(-30,30,-86,86,8,24)
box(-30.5,30.5,28,84,24.01,31)
box(-29.5,29.5,-62,37,24.02,53,(-24,24,-29,14))
coll.append('end\n');(SRC/'collision.smd').write_text(''.join(coll))
coll=[header(),'skeleton\n',pose(),'end\ntriangles\n']
box(-25.5,25.5,-50,32,12.8,13.3,material=material_names[4])
box(-25.5,25.5,31.5,32.0,13.4,32,material=material_names[4])
box(-25.5,25.5,23,37.5,32.2,36.4,material=material_names[4])
coll.append('end\n');(SRC/'cabin_lining.smd').write_text(''.join(coll))

qc=['$modelname "civic2004/civic_2004.mdl"','$upaxis Z','$origin 0 0 0 -90','$surfaceprop "metal"','$cdmaterials "models/civic2004"','$contents "solid"','$mostlyopaque','$maxverts 65534']
qc += ['$hboxset "default"','$hbox 0 "chassis" -37 -88 7 37 88 56',
       '$hboxset "entryboxes"','$hbox 0 "chassis" -50 -30 0 -25 30 60',
       '$hboxset "exitboxes"','$hbox 0 "chassis" -52 -25 0 -35 25 65']
for i,f in enumerate(lod_files[0]): qc.append(f'$body "part{i}" "{f}.smd"')
qc.append('$body "cabin_lining" "cabin_lining.smd"')
for level,distance in [(1,35),(2,75)]:
    qc += [f'$lod {distance}','{']
    for f in lod_files[0]:
        target=f.replace('lod0_',f'lod{level}_')
        if target in lod_files[level]:qc.append(f'    replacemodel "{f}.smd" "{target}.smd"')
    qc.append('    replacematerial "body_paint" "body_paint_lod"')
    qc += ['}']
qc += ['$animation reference "idle.smd"','$sequence idle "idle.smd" loop fps 30 ACT_IDLE 1']
for n,(s,t,w) in bone_ids.items():
    qc += [f'$poseparameter vehicle_wheel_{n}_height 0 1',f'$poseparameter vehicle_wheel_{n}_spin -180 180 loop 360',
      f'$attachment "wheel_{n}" "wheel_{n}" 0 0 0',
      f'$animation height_{n}_zero "idle.smd" subtract reference 0',
      f'$animation height_{n}_full "height_{n}.smd" subtract reference 0',
      f'$sequence suspension_{n} {{ height_{n}_zero height_{n}_full blend vehicle_wheel_{n}_height 0 1 delta autoplay }}',
      f'$animation wheelspin_{n} "spin_{n}.smd" subtract reference 0',
      f'$sequence rolling_{n} {{ wheelspin_{n} loop fps 30 delta autoplay posecycle vehicle_wheel_{n}_spin }}']
qc += ['$poseparameter vehicle_steer -1 1','$poseparameter vehicle_action 0 1','$poseparameter vehicle_guage 0 1',
 '$animation steer_left "steer_left.smd" subtract reference 0','$animation steer_right "steer_right.smd" subtract reference 0',
 '$sequence steering { steer_left steer_right blend vehicle_steer -1 1 delta autoplay }',
 '$attachment "vehicle_driver_eyes" "chassis" -13 -8 45 rotate 0 90 0',
 '$attachment "vehicle_feet_passenger0" "chassis" -13 -7 16 rotate 0 90 0',
 '$attachment "vehicle_driver_exit" "chassis" -52 3 4 rotate 0 180 0',
 '$attachment "vehicle_engine" "chassis" 0 58 23',
 '$attachment "headlight_left" "chassis" -25 84 28 rotate 0 90 0',
 '$attachment "headlight_right" "chassis" 25 84 28 rotate 0 90 0',
 '$collisionmodel "collision.smd" { $mass 1180 $inertia 1.0 $damping 0 $rotdamping 0 $concave }',
 ]
(SRC/'civic_2004.qc').write_text('\n'.join(qc)+'\n')
report['wheel_centers']={n:list(c) for n,c in centers.items()}
report['used_materials']=sorted(used)
report['body_palette']=p
(WORK/'export-report.json').write_text(json.dumps(report,indent=2))
print('SOURCE_EXPORT_COMPLETE',sum(r['triangles'] for r in report['levels'] if r['level']==0),'triangles;',len(used),'materials')
