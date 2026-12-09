if SERVER then AddCSLuaFile() end

local model = "models/civic2004/civic_2004.mdl"
local vehicleScript = "scripts/vehicles/civic_2004.txt"
local function isCivic(ent)
    return IsValid(ent) and ent:IsVehicle() and ent:GetModel() == model
end

list.Set("Vehicles", "civic_2004", {
    Name = "2004 Honda Civic Coupe",
    Model = model,
    Class = "prop_vehicle_jeep",
    Category = "Honda Civic",
    Author = "shlummie",
    Information = "WASD: drive | Space: handbrake | E: enter/exit | Ctrl: camera | F: lights | R: horn",
    KeyValues = { vehiclescript = vehicleScript, EnableGun = "0", limitview = "0" },
    Members = { Civic2004 = true },
    Offset = 12
})

if SERVER then
    hook.Add("PlayerSpawnedVehicle", "Civic2004.Setup", function(ply, ent)
        if not isCivic(ent) then return end
        ent:SetVehicleEntryAnim(false)
        ent:SetCameraDistance(1.4)
        ent:SetThirdPersonMode(true)
        ent:SetNWBool("Civic2004.Lights", false)
    end)

    hook.Add("PlayerEnteredVehicle", "Civic2004.Entry", function(ply, ent)
        if not isCivic(ent) then return end
        ent:SetVehicleEntryAnim(false)
        ply:ChatPrint("Civic: WASD drive, Space handbrake, E exit, Ctrl camera, F lights, R horn.")
    end)

    hook.Add("PlayerSwitchFlashlight", "Civic2004.Lights", function(ply)
        local ent = ply:GetVehicle()
        if not isCivic(ent) then return end
        ent:SetNWBool("Civic2004.Lights", not ent:GetNWBool("Civic2004.Lights"))
        return false
    end)

    hook.Add("KeyPress", "Civic2004.Horn", function(ply, key)
        local ent = ply:GetVehicle()
        if key ~= IN_RELOAD or not isCivic(ent) then return end
        if (ent.CivicNextHorn or 0) > CurTime() then return end
        ent.CivicNextHorn = CurTime() + 0.6
        ent:EmitSound("civic2004/horn.wav", 75, 100, 0.7)
    end)

    -- A direct console spawn is useful when a spawn-menu cache is stale.
    concommand.Add("civic_spawn", function(ply)
        if not IsValid(ply) or not ply:Alive() then return end
        if not ply:CheckLimit("vehicles") then return end
        if hook.Run("PlayerSpawnVehicle", ply, model, "civic_2004", list.Get("Vehicles").civic_2004) == false then return end
        local trace = ply:GetEyeTrace()
        if trace.HitSky or trace.HitPos:DistToSqr(ply:GetPos()) > 1500 * 1500 then return end
        local ent = ents.Create("prop_vehicle_jeep")
        if not IsValid(ent) then return end
        ent:SetModel(model)
        ent:SetKeyValue("vehiclescript", vehicleScript)
        ent:SetKeyValue("EnableGun", "0")
        ent:SetPos(trace.HitPos + trace.HitNormal * 14)
        ent:SetAngles(Angle(0, ply:EyeAngles().y - 90, 0))
        ent:Spawn()
        ent:Activate()
        ent:SetVehicleClass("civic_2004")
        ent:SetCreator(ply)
        ent.VehicleTable = list.Get("Vehicles").civic_2004
        ply:AddCount("vehicles", ent)
        ply:AddCleanup("vehicles", ent)
        undo.Create("2004 Honda Civic Coupe")
            undo.AddEntity(ent)
            undo.SetPlayer(ply)
        undo.Finish()
        hook.Run("PlayerSpawnedVehicle", ply, ent)
    end)
end

if CLIENT then
    local glow = Material("sprites/light_glow02_add")
    local lights = {}

    hook.Add("Think", "Civic2004.ProjectedLights", function()
        for ent, lamp in pairs(lights) do
            if not isCivic(ent) or not ent:GetNWBool("Civic2004.Lights") or ent:GetPos():DistToSqr(EyePos()) > 2500^2 then
                lamp:Remove()
                lights[ent] = nil
            end
        end
        for _, ent in ipairs(ents.FindByModel(model)) do
            if not ent:GetNWBool("Civic2004.Lights") or ent:GetPos():DistToSqr(EyePos()) > 2500^2 then continue end
            local lamp = lights[ent]
            if not IsValid(lamp) then
                lamp = ProjectedTexture()
                if not IsValid(lamp) then continue end
                lamp:SetTexture("effects/flashlight001")
                lamp:SetFOV(65)
                lamp:SetFarZ(900)
                lamp:SetBrightness(2)
                lamp:SetEnableShadows(false)
                lamp:SetColor(Color(255, 245, 225))
                lights[ent] = lamp
            end
            lamp:SetPos(ent:LocalToWorld(Vector(0, 85, 28)))
            lamp:SetAngles(ent:LocalToWorldAngles(Angle(5, 90, 0)))
            lamp:Update()
        end
    end)

    hook.Add("PostDrawTranslucentRenderables", "Civic2004.LightSprites", function(depth, sky)
        if depth or sky then return end
        render.SetMaterial(glow)
        for _, ent in ipairs(ents.FindByModel(model)) do
            local on = ent:GetNWBool("Civic2004.Lights")
            local driver = ent:GetDriver()
            local braking = IsValid(driver) and (driver:KeyDown(IN_BACK) or driver:KeyDown(IN_JUMP))
            if on then
                for _, x in ipairs({-25, 25}) do
                    render.DrawSprite(ent:LocalToWorld(Vector(x, 85, 28)), 12, 12, Color(255, 241, 210))
                end
            end
            if on or braking then
                for _, x in ipairs({-26, 26}) do
                    render.DrawSprite(ent:LocalToWorld(Vector(x, -84, 29)), braking and 14 or 8, braking and 14 or 8, Color(255, 25, 15))
                end
            end
        end
    end)

    hook.Add("HUDPaint", "Civic2004.Speedometer", function()
        local ent = LocalPlayer():GetVehicle()
        if not isCivic(ent) then return end
        draw.SimpleText(math.Round(ent:GetVelocity():Length() * 0.0568182) .. " MPH", "Trebuchet24", ScrW() - 42, ScrH() - 76, Color(245, 245, 245), TEXT_ALIGN_RIGHT)
        draw.SimpleText("CIVIC  |  E exit   CTRL camera   F lights", "DermaDefault", ScrW() - 42, ScrH() - 46, Color(220, 220, 220), TEXT_ALIGN_RIGHT)
    end)
end
