-- Temporary local test harness. Removed from the installed addon after validation.
AddCSLuaFile("civic2004_verify_client.lua")
local report = {checks = {}, samples = {}, status = "starting", utc = os.date("!%Y-%m-%dT%H:%M:%SZ")}
local function save()
    file.Write("civic2004_verification.json", util.TableToJSON(report, true))
end
local function check(name, pass, data)
    report.checks[#report.checks + 1] = {name = name, pass = pass, data = data}
    print("CIVIC_TEST " .. name .. " " .. tostring(pass) .. " " .. util.TableToJSON(data or {}))
    save()
end
local car, ply, start, phase, phaseTime
local function sample(tag)
    if not IsValid(car) then return end
    local contacts = 0
    for i = 0, 3 do
        local pos, surface, contact = car:GetWheelContactPoint(i)
        if contact then contacts = contacts + 1 end
    end
    local modelForward=(car:GetAttachment(car:LookupAttachment("wheel_fl")).Pos-car:GetAttachment(car:LookupAttachment("wheel_rl")).Pos):GetNormalized()
    local s = {tag = tag, pos = car:GetPos(), angles = car:GetAngles(), speed = car:GetVelocity():Length(), signedSpeed = car:GetVelocity():Dot(modelForward), forward=modelForward, right=car:GetRight(), contacts = contacts, throttle = car:GetThrottle(), steer = car:GetSteering()}
    report.samples[#report.samples+1] = s
    save()
    return s
end
local function finish()
    hook.Remove("StartCommand", "Civic2004.VerifyInput")
    timer.Remove("Civic2004.VerifySample")
    phase = nil
    local final = sample("finished")
    ply:ExitVehicle()
    check("driver_exit", not ply:InVehicle(), {})
    ply:SetPos(car:LocalToWorld(Vector(-80, 0, 12)))
    ply:SetEyeAngles((car:WorldSpaceCenter()-ply:EyePos()):Angle())
    report.status = "complete"
    report.passed = true
    for _, c in ipairs(report.checks) do if not c.pass then report.passed = false end end
    save()
    print("CIVIC_TEST_COMPLETE " .. tostring(report.passed))
    ply:SendLua("CIVIC_VERIFY_CAPTURE='final'; CIVIC_VERIFY_END_AT=CurTime()+3")
end

local function run()
    ply = player.GetHumans()[1]
    if not IsValid(ply) then return false end
    check("vehicle_registered", istable(list.Get("Vehicles").civic_2004), {})
    local model = "models/civic2004/civic_2004.mdl"
    check("model_valid", util.IsValidModel(model), {})
    local trace=util.TraceLine({start=Vector(2000,2000,1000),endpos=Vector(2000,2000,-20000),mask=MASK_SOLID_BRUSHONLY})
    check("test_ground", trace.Hit and not trace.HitSky, {pos=trace.HitPos})
    car=ents.Create("prop_vehicle_jeep")
    car:SetModel(model)
    car:SetKeyValue("vehiclescript","scripts/vehicles/civic_2004.txt")
    car:SetKeyValue("EnableGun","0")
    car:SetPos(trace.HitPos+Vector(0,0,22))
    car:SetAngles(Angle(0,-90,0))
    car:Spawn()
    car:Activate()
    car:SetVehicleClass("civic_2004")
    hook.Run("PlayerSpawnedVehicle",ply,car)
    check("vehicle_initialized", car:IsValidVehicle(), {wheels=car:GetWheelCount(),mass=car:GetPhysicsObject():GetMass(),params=car:GetVehicleParams()})
    check("four_physical_wheels",car:GetWheelCount()==4,{})
    check("collision_hull",car:GetPhysicsObject():IsValid() and car:GetPhysicsObject():GetMass()>1000,{mins=car:OBBMins(),maxs=car:OBBMaxs(),volume=car:GetPhysicsObject():GetVolume()})
    local params=car:GetVehicleParams()
    local attachments={}
    for _,name in ipairs({"wheel_fl","wheel_fr","wheel_rl","wheel_rr","vehicle_driver_eyes","vehicle_feet_passenger0"}) do
        local id=car:LookupAttachment(name)
        local a=id>0 and car:GetAttachment(id)
        attachments[name]=a and car:WorldToLocal(a.Pos) or false
    end
    report.attachments=attachments
    check("attachments",attachments.wheel_fl and attachments.wheel_fr and attachments.wheel_rl and attachments.wheel_rr and attachments.vehicle_driver_eyes ~= false,attachments)
    check("vehicle_axis",attachments.wheel_fl.y>50 and attachments.wheel_fr.y>50 and attachments.wheel_rl.y< -40 and attachments.wheel_fl.x< -20,attachments)
    local heights={}
    for i=0,3 do heights[#heights+1]=car:GetWheelTotalHeight(i) end
    check("suspension_travel", heights[1]>4 and heights[1]<7 and heights[2]>4 and heights[3]>4 and heights[4]>4,heights)
    ply:SendLua("CIVIC_VERIFY_ENT=Entity("..car:EntIndex().."); include('civic2004_verify_client.lua')")
    timer.Simple(4,function()
        if not IsValid(car) or not IsValid(ply) then return end
        local settled=sample("settled")
        check("settles_upright",math.abs(settled.angles.r)<10 and math.abs(settled.angles.p)<10,{angles=settled.angles,contacts=settled.contacts})
        check("wheels_grounded",settled.contacts==4,{contacts=settled.contacts})
        ply:SendLua("CIVIC_VERIFY_CAPTURE='parked'")
        timer.Simple(1,function()
            ply:EnterVehicle(car)
            check("driver_entry",ply:GetVehicle()==car,{driver=IsValid(car:GetDriver())})
            timer.Simple(0.25,function() ply:SendLua("CIVIC_VERIFY_CAPTURE='seated'") end)
            timer.Simple(0.6,function() ply:SendLua("CIVIC_VERIFY_INTERIOR=true; CIVIC_VERIFY_CAPTURE='interior'") end)
            timer.Simple(1,function() ply:SendLua("CIVIC_VERIFY_INTERIOR=false") end)
            start=car:GetPos()
            phase="park"
            timer.Simple(1.5,function() phase="forward" end)
            phaseTime=CurTime()
            car:StartEngine(true)
            hook.Add("StartCommand","Civic2004.VerifyInput",function(p,cmd)
                if p~=ply or not phase then return end
                cmd:ClearButtons();cmd:ClearMovement()
                if phase=="forward" then cmd:SetButtons(IN_FORWARD);cmd:SetForwardMove(10000)
                elseif phase=="turn" then cmd:SetButtons(bit.bor(IN_FORWARD,IN_MOVERIGHT));cmd:SetForwardMove(10000);cmd:SetSideMove(10000)
                elseif phase=="brake" then cmd:SetButtons(IN_JUMP)
                elseif phase=="reverse" then cmd:SetButtons(IN_BACK);cmd:SetForwardMove(-10000) end
            end)
            timer.Create("Civic2004.VerifySample",0.5,0,function() sample(phase or "idle") end)
            timer.Simple(6.5,function()
                local s=sample("forward_end")
                check("accelerates_forward",s.speed>100 and car:GetPos():Distance(start)>150 and s.signedSpeed>100,{distance=car:GetPos():Distance(start),speed=s.speed,signedSpeed=s.signedSpeed})
                report.steeringStart=car:GetAngles().y
                phase="turn"
                timer.Simple(2,function()
                    local s=sample("turn_end")
                    local yaw=math.abs(math.AngleDifference(car:GetAngles().y,report.steeringStart))
                    check("steers",yaw>8,{yaw_change=yaw})
                    local steeringPosition,steeringAngles=car:GetBonePosition(car:LookupBone("steer_fl"))
                    local wheelYaw=math.AngleDifference(steeringAngles.y,car:GetAngles().y)
                    check("wheel_steering_animation",wheelYaw< -4,{wheelYaw=wheelYaw,steeringPose=car:GetPoseParameter("vehicle_steer")})
                    local a=car:GetAttachment(car:LookupAttachment("vehicle_driver_eyes"))
                    report.driver_view={position=car:WorldToLocal(a.Pos),angles=car:WorldToLocalAngles(a.Ang)}
                    local lightResult=hook.Run("PlayerSwitchFlashlight",ply,true)
                    check("headlight_toggle",car:GetNWBool("Civic2004.Lights") and lightResult==false,{})
                    hook.Run("KeyPress",ply,IN_RELOAD)
                    check("horn_asset",file.Exists("sound/civic2004/horn.wav","GAME"),{})
                    report.brakeStartSpeed=s.speed
                    phase="brake"
                    timer.Simple(2,function()
                        local s=sample("brake_end")
                        check("handbrake",s.speed<report.brakeStartSpeed*.6,{before=report.brakeStartSpeed,after=s.speed})
                        phase="reverse"
                        timer.Simple(5,function()
                            local s=sample("reverse_end")
                            check("reverses",s.signedSpeed< -30,{signedSpeed=s.signedSpeed})
                            phase="brake"
                            car:SetNWBool("Civic2004.Lights",true)
                            timer.Simple(1.5,finish)
                        end)
                    end)
                end)
            end)
        end)
    end)
    return true
end
hook.Add("InitPostEntity","Civic2004.VerifyStart",function()
    timer.Create("Civic2004.VerifyWait",1,30,function()
        if #player.GetHumans()==0 then return end
        timer.Remove("Civic2004.VerifyWait")
        local ok,err=xpcall(run,debug.traceback)
        if not ok then report.status="error";report.error=err;save();ErrorNoHalt(err) end
    end)
end)
