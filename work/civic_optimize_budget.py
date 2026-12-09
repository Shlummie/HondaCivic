import re
def wheel_id(name):
    m=re.search(r'\b(FL|FR|RL|RR)\b',name)
    return m.group(1) if m else None
def budget(info):
    n=info['name'];q=info['triangles'];kind=info['type'];group=info['collections'][0].split('.')[-1]
    if n=='Continuous exterior body shell':return 24000
    if n in ['Front windshield','Rear heated glass']:return 1100
    if n.startswith('Door side glass ') and 'bonded' not in n:return 450
    if n.startswith('Coupe rear quarter glass ') and 'bonded' not in n:return 240
    if n.startswith('OEM mirror painted cap'):return 600
    if n.startswith('OEM mirror rolled rear bezel'):return 320
    if n.startswith('OEM mirror reflective glass'):return 250
    if n.startswith('OEM mirror folding pedestal'):return 160
    if n=='OEM upper grille molded honeycomb':return 4800
    if n=='OEM upper grille fitted surround':return 650
    if n=='OEM upper grille recessed backing':return 80
    if n.startswith('Tail lamp horizontal optical flutes'):return 850
    if n.startswith('OEM headlamp amber optical flutes'):return 250
    if n.startswith(('OEM headlamp smooth clear lens','Tail lamp red outer cover')):return 700
    if n.startswith('OEM headlamp stamped silver bezel'):return 500
    if 'faceted reflector' in n:return 550
    if 'bulb' in n or 'halogen capsule' in n:return 40
    if 'prismatic ring' in n:return 80
    if n=='Stamped floorpan with tunnel and rear-seat rise':return 1500
    if n=='Closed roof interior headlining':return 220
    if n=='Rear demister and embedded antenna':return 600
    if wheel_id(n):
        if n.startswith('195-60R15 tire'):return 1400
        if n.startswith('OEM curved five-spoke casting'):return 1600
        if n.startswith('15x6 alloy rim barrel'):return 350
        if n.startswith('Machined outer rim lip'):return 220
        if n.startswith('Circumferential tread'):return 900
        if n.startswith(('Tire radial embossing','Tire size embossing')):return 500
        if kind=='CURVE':return 80
        return min(180,max(24,int(q*.16)))
    if kind=='FONT':return 500
    if group=='Underbody':return min(80,max(24,int(q*.10)))
    if group=='Interior':return min(120,max(24,int(q*.14)))
    if group=='Lights':return min(150,max(24,int(q*.15)))
    if kind=='CURVE':return min(380,max(40,int(q*.16)))
    if 'deep shadow' in n:return 100
    return min(450,max(32,int(q*.2)))
