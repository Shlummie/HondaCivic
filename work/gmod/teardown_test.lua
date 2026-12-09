-- One-shot teardown of the temporary verification hooks, without closing GMod.
hook.Remove("StartCommand", "Civic2004.VerifyInput")
hook.Remove("InitPostEntity", "Civic2004.VerifyStart")
timer.Remove("Civic2004.VerifyWait")
timer.Remove("Civic2004.VerifySample")
for _,ply in ipairs(player.GetHumans()) do
    ply:SendLua([[
        hook.Remove('CalcView','Civic2004.VerifyCamera')
        hook.Remove('CalcView','Civic2004.CabinCheck')
        hook.Remove('HUDShouldDraw','Civic2004.VerifyHUD')
        hook.Remove('PostRender','Civic2004.VerifyCapture')
        hook.Remove('PostRender','Civic2004.CabinCapture')
        CIVIC_VERIFY_ENT=nil
        CIVIC_VERIFY_CAPTURE=nil
        CIVIC_VERIFY_INTERIOR=nil
        CIVIC_VERIFY_END_AT=nil
        local lodMat=Material('models/civic2004/body_paint_lod')
        local v=ents.FindByModel('models/civic2004/civic_2004.mdl')[1]
        if IsValid(v) then
            hook.Add('GetMotionBlurValues','Civic2004.FinalCapture',function() return 0,0,0,0 end)
            hook.Add('CalcView','Civic2004.FinalCapture',function()
                local a=v:GetAttachment(v:LookupAttachment('vehicle_driver_eyes'))
                return {origin=a.Pos,angles=a.Ang,fov=80,drawviewer=false,znear=2}
            end)
            timer.Simple(1,function()
                hook.Add('PostRender','Civic2004.FinalCapture',function()
                    hook.Remove('PostRender','Civic2004.FinalCapture')
                    local data=render.Capture({format='jpeg',quality=94,x=0,y=0,w=ScrW(),h=ScrH(),alpha=false})
                    if data then file.Write('civic2004_interior_final.jpg',data) end
                    hook.Remove('CalcView','Civic2004.FinalCapture')
                    hook.Remove('GetMotionBlurValues','Civic2004.FinalCapture')
                    file.Write('civic2004_client_teardown.json',util.TableToJSON({release='20260923_release_1',lod_material_valid=not lodMat:IsError(),camera_hook_removed=not (hook.GetTable().CalcView or {})['Civic2004.VerifyCamera'] and not (hook.GetTable().CalcView or {})['Civic2004.FinalCapture']},true))
                end)
            end)
        end
    ]])
end
file.Write("civic2004_teardown.json",util.TableToJSON({release="20260923_release_1",input_hook_removed=not (hook.GetTable().StartCommand or {})["Civic2004.VerifyInput"],test_timer_removed=not timer.Exists("Civic2004.VerifySample"),utc=os.date("!%Y-%m-%dT%H:%M:%SZ")},true))
print("CIVIC_VERIFICATION_TEARDOWN_COMPLETE")
