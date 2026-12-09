from pathlib import Path
exec(Path(r'work/civic_red_common.py').read_text(),globals())
root=bpy.data.objects['Civic 2004 EX - Vehicle']
if not root.get('quarter_glass_seat_recess_done'):
    for side in [-1,1]:
        glass=bpy.data.objects['Coupe rear quarter glass '+str(side)]
        for v in glass.data.vertices:v.co.y-=side*.008
        glass.data.update()
        border=bpy.data.objects['Coupe rear quarter glass bonded black frit '+str(side)]
        half=len(border.data.vertices)//2
        for v in list(border.data.vertices)[half:]:v.co.y-=side*.008
        border.data.update()
    root['quarter_glass_seat_recess_done']=True
save()
result={'quarter_glass_bond_seat_recess_mm':8}
