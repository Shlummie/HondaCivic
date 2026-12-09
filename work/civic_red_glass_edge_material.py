from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
counts={}
for side in [-1,1]:
    for name in ['Door side glass','Coupe rear quarter glass']:
        obj=bpy.data.objects[name+' '+str(side)]
        points=[Vector((p.co.x,p.co.z)) for p in bpy.data.objects[name+' bonded black reveal '+str(side)].data.splines[0].points]
        if material('Black trim') not in list(obj.data.materials):obj.data.materials.append(material('Black trim'))
        idx=list(obj.data.materials).index(material('Black trim'));count=0
        for face in obj.data.polygons:
            c=Vector((face.center.x,face.center.z));distance=999
            for a,b in zip(points,points[1:]+points[:1]):
                ab=b-a;t=max(0,min(1,(c-a).dot(ab)/max(ab.length_squared,1e-15)))
                distance=min(distance,(c-(a+ab*t)).length)
            if distance<.0085 or abs(face.normal.y)<.40:
                face.material_index=idx;count+=1
        counts[obj.name]=count
roofcam=bpy.data.objects['Camera - Roof inspection'];roofcam.rotation_euler=(0,0,0)
scene=bpy.context.scene;scene.camera=bpy.data.objects['Camera - Front three quarter']
save()
result={'black_glazing_edge_faces':counts,'roof_camera':'full car in landscape orientation'}
