from pathlib import Path
import os, re, wave, math, struct

root=Path(__file__).resolve().parents[2]
addon=root/'outputs/GMod-Civic/honda_civic_2004'
gmod=Path(os.environ.get('GMOD_ROOT',r'C:\Program Files (x86)\Steam\steamapps\common\GarrysMod'))
text=(gmod/'sourceengine/scripts/vehicles/jeep_test.txt').read_text()
params={'massCenterOverride':'0 0 13','massoverride':'1180','addgravity':'0','horsepower':'127','maxrpm':'6800','maxspeed':'105','maxReverseSpeed':'18','axleratio':'4.41','shiftuprpm':'6200','shiftdownrpm':'2300','degreesSlow':'32','degreesFast':'10','degreesBoost':'10','slowcarspeed':'20','fastcarspeed':'65','slowSteeringRate':'3.5','fastSteeringRate':'1.6','powerSlideAccel':'0','springConstant':'65','springDamping':'1.0','springDampingCompression':'4','stabilizerConstant':'20','radius':'12.05','mass':'24'}
for key,value in params.items():
    text=re.sub(r'("'+re.escape(key)+r'"\s*)"[^"]*"',lambda m:m[1]+'"'+value+'"',text)
text=re.sub(r'\s*"boost"\s*\{[^}]*\}', '',text,count=1)
torque=iter(['1','0']);brakes=iter(['0.65','0.35'])
text=re.sub(r'("torquefactor"\s*)"[^"]*"',lambda m:m[1]+'"'+next(torque)+'"',text)
text=re.sub(r'("brakefactor"\s*)"[^"]*"',lambda m:m[1]+'"'+next(brakes)+'"',text)
text='// Civic 2004. Front-wheel drive, four physical wheels, automatic gearbox.\n'+text
(addon/'scripts/vehicles').mkdir(parents=True,exist_ok=True)
(addon/'scripts/vehicles/civic_2004.txt').write_text(text)
# Locally synthesized dual-tone horn; the engine uses GMod's built-in vehicle sounds.
(addon/'sound/civic2004').mkdir(parents=True,exist_ok=True)
rate=22050;duration=.42
with wave.open(str(addon/'sound/civic2004/horn.wav'),'wb') as f:
    f.setparams((1,2,rate,0,'NONE','not compressed'))
    data=[]
    for i in range(round(rate*duration)):
        t=i/rate;env=min(1,t/.012,(duration-t)/.03)
        s=sum(math.sin(2*math.pi*hz*t)*gain for hz,gain in [(420, .32),(510,.32),(840,.08),(1020,.07)])
        data.append(struct.pack('<h',round(24000*env*s)))
    f.writeframes(b''.join(data))
lua=addon/'lua/autorun/civic_2004.lua'
lua.write_text(lua.read_text().replace('vehicles/v8/vehicle_impact_heavy1.wav", 70, 120, 0.45','civic2004/horn.wav", 75, 100, 0.7'))
print('VEHICLE_SCRIPT_AND_HORN_READY')
