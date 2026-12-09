-- One-shot, local visual check; replaces the already-loaded temporary harness.
timer.Simple(0.5,function()
    local ply=player.GetHumans()[1]
    local car=ents.FindByModel("models/civic2004/civic_2004.mdl")[1]
    if not IsValid(ply) or not IsValid(car) then return end
    ply:SendLua([[
        local v=Entity(]]..car:EntIndex()..[[)
        v:SetSubMaterial()
        v:SetLOD(0)
        local counts={}
        for lod=0,2 do
            local rows=util.GetModelMeshes(v:GetModel(),lod)
            counts[lod+1]={lod=lod,total=0,body=0}
            for _,mesh in ipairs(rows or {}) do
                counts[lod+1].total=counts[lod+1].total+#mesh.triangles/3
                if string.find(mesh.material,'body_paint',1,true) then counts[lod+1].body=counts[lod+1].body+#mesh.triangles/3 end
            end
        end
        file.Write('civic2004_lod_audit.json',util.TableToJSON(counts,true))
        hook.Add('CalcView','Civic2004.CabinCheck',function()
            local a=v:GetAttachment(v:LookupAttachment('vehicle_driver_eyes'))
            return {origin=a.Pos,angles=a.Ang,fov=80,drawviewer=false,znear=2}
        end)
        timer.Simple(1,function()
            hook.Add('PostRender','Civic2004.CabinCapture',function()
                hook.Remove('PostRender','Civic2004.CabinCapture')
                local data=render.Capture({format='jpeg',quality=92,x=0,y=0,w=ScrW(),h=ScrH(),alpha=false})
                if data then file.Write('civic2004_cabin_lod0.jpg',data) end
                timer.Simple(.1,function()hook.Remove('CalcView','Civic2004.CabinCheck')end)
            end)
        end)
    ]])
end)
