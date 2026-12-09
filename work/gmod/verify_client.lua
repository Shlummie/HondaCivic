local vehicle=CIVIC_VERIFY_ENT
local report={materials={},status="loaded"}
for _,path in ipairs(vehicle:GetMaterials()) do
    local mat=Material(path)
    report.materials[#report.materials+1]={path=path,error=mat:IsError()}
end
report.lods={}
for lod=0,2 do
    local result={lod=lod,total=0,body=0}
    for _,mesh in ipairs(util.GetModelMeshes(vehicle:GetModel(),lod) or {}) do
        result.total=result.total+#mesh.triangles/3
        if string.find(mesh.material,'body_paint',1,true) then result.body=result.body+#mesh.triangles/3 end
    end
    result.pass=result.body>5000
    report.lods[#report.lods+1]=result
end
file.Write("civic2004_client_verification.json",util.TableToJSON(report,true))
hook.Add("CalcView","Civic2004.VerifyCamera",function(ply,pos,angles,fov)
    if CIVIC_VERIFY_END_AT and CurTime()>CIVIC_VERIFY_END_AT then
        hook.Remove("CalcView","Civic2004.VerifyCamera")
        return
    end
    if not IsValid(vehicle) then return end
    if CIVIC_VERIFY_INTERIOR then
        local a=vehicle:GetAttachment(vehicle:LookupAttachment("vehicle_driver_eyes"))
        return {origin=a.Pos,angles=a.Ang,fov=80,drawviewer=false,znear=2}
    end
    local origin=vehicle:LocalToWorld(Vector(-155,218,103))
    return {origin=origin,angles=(vehicle:LocalToWorld(Vector(0,0,23))-origin):Angle(),fov=50,drawviewer=true,znear=2}
end)
hook.Add("HUDShouldDraw","Civic2004.VerifyHUD",function()
    if CIVIC_VERIFY_END_AT and CurTime()>CIVIC_VERIFY_END_AT then hook.Remove("HUDShouldDraw","Civic2004.VerifyHUD");return end
    return false
end)
hook.Add("PostRender","Civic2004.VerifyCapture",function()
    if not CIVIC_VERIFY_CAPTURE then return end
    local tag=CIVIC_VERIFY_CAPTURE
    CIVIC_VERIFY_CAPTURE=nil
    local data=render.Capture({format="jpeg",quality=92,x=0,y=0,w=ScrW(),h=ScrH(),alpha=false})
    if data then file.Write("civic2004_"..tag..".jpg",data) end
end)
