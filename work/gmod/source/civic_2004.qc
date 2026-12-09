$modelname "civic2004/civic_2004.mdl"
$upaxis Z
$origin 0 0 0 -90
$surfaceprop "metal"
$cdmaterials "models/civic2004"
$contents "solid"
$mostlyopaque
$maxverts 65534
$hboxset "default"
$hbox 0 "chassis" -37 -88 7 37 88 56
$hboxset "entryboxes"
$hbox 0 "chassis" -50 -30 0 -25 30 60
$hboxset "exitboxes"
$hbox 0 "chassis" -52 -25 0 -35 25 65
$body "part0" "lod0_wheel_fl_001.smd"
$body "part1" "lod0_underbody.smd"
$body "part2" "lod0_wheel_fr_001.smd"
$body "part3" "lod0_wheel_rl_001.smd"
$body "part4" "lod0_wheel_rr_001.smd"
$body "part5" "lod0_interior.smd"
$body "part6" "lod0_exterior_details.smd"
$body "part7" "lod0_lamp_lenses_no_shadow.smd"
$body "part8" "lod0_lamp_lenses.smd"
$body "part9" "lod0_body.smd"
$body "part10" "lod0_windows.smd"
$body "cabin_lining" "cabin_lining.smd"
$lod 35
{
    replacemodel "lod0_wheel_fl_001.smd" "lod1_wheel_fl_001.smd"
    replacemodel "lod0_underbody.smd" "lod1_underbody.smd"
    replacemodel "lod0_wheel_fr_001.smd" "lod1_wheel_fr_001.smd"
    replacemodel "lod0_wheel_rl_001.smd" "lod1_wheel_rl_001.smd"
    replacemodel "lod0_wheel_rr_001.smd" "lod1_wheel_rr_001.smd"
    replacemodel "lod0_interior.smd" "lod1_interior.smd"
    replacemodel "lod0_exterior_details.smd" "lod1_exterior_details.smd"
    replacemodel "lod0_lamp_lenses_no_shadow.smd" "lod1_lamp_lenses_no_shadow.smd"
    replacemodel "lod0_lamp_lenses.smd" "lod1_lamp_lenses.smd"
    replacemodel "lod0_body.smd" "lod1_body.smd"
    replacemodel "lod0_windows.smd" "lod1_windows.smd"
    replacematerial "body_paint" "body_paint_lod"
}
$lod 75
{
    replacemodel "lod0_wheel_fl_001.smd" "lod2_wheel_fl_001.smd"
    replacemodel "lod0_underbody.smd" "lod2_underbody.smd"
    replacemodel "lod0_wheel_fr_001.smd" "lod2_wheel_fr_001.smd"
    replacemodel "lod0_wheel_rl_001.smd" "lod2_wheel_rl_001.smd"
    replacemodel "lod0_wheel_rr_001.smd" "lod2_wheel_rr_001.smd"
    replacemodel "lod0_interior.smd" "lod2_interior.smd"
    replacemodel "lod0_exterior_details.smd" "lod2_exterior_details.smd"
    replacemodel "lod0_lamp_lenses_no_shadow.smd" "lod2_lamp_lenses_no_shadow.smd"
    replacemodel "lod0_lamp_lenses.smd" "lod2_lamp_lenses.smd"
    replacemodel "lod0_body.smd" "lod2_body.smd"
    replacemodel "lod0_windows.smd" "lod2_windows.smd"
    replacematerial "body_paint" "body_paint_lod"
}
$animation reference "idle.smd"
$sequence idle "idle.smd" loop fps 30 ACT_IDLE 1
$poseparameter vehicle_wheel_fl_height 0 1
$poseparameter vehicle_wheel_fl_spin -180 180 loop 360
$attachment "wheel_fl" "wheel_fl" 0 0 0
$animation height_fl_zero "idle.smd" subtract reference 0
$animation height_fl_full "height_fl.smd" subtract reference 0
$sequence suspension_fl { height_fl_zero height_fl_full blend vehicle_wheel_fl_height 0 1 delta autoplay }
$animation wheelspin_fl "spin_fl.smd" subtract reference 0
$sequence rolling_fl { wheelspin_fl loop fps 30 delta autoplay posecycle vehicle_wheel_fl_spin }
$poseparameter vehicle_wheel_fr_height 0 1
$poseparameter vehicle_wheel_fr_spin -180 180 loop 360
$attachment "wheel_fr" "wheel_fr" 0 0 0
$animation height_fr_zero "idle.smd" subtract reference 0
$animation height_fr_full "height_fr.smd" subtract reference 0
$sequence suspension_fr { height_fr_zero height_fr_full blend vehicle_wheel_fr_height 0 1 delta autoplay }
$animation wheelspin_fr "spin_fr.smd" subtract reference 0
$sequence rolling_fr { wheelspin_fr loop fps 30 delta autoplay posecycle vehicle_wheel_fr_spin }
$poseparameter vehicle_wheel_rl_height 0 1
$poseparameter vehicle_wheel_rl_spin -180 180 loop 360
$attachment "wheel_rl" "wheel_rl" 0 0 0
$animation height_rl_zero "idle.smd" subtract reference 0
$animation height_rl_full "height_rl.smd" subtract reference 0
$sequence suspension_rl { height_rl_zero height_rl_full blend vehicle_wheel_rl_height 0 1 delta autoplay }
$animation wheelspin_rl "spin_rl.smd" subtract reference 0
$sequence rolling_rl { wheelspin_rl loop fps 30 delta autoplay posecycle vehicle_wheel_rl_spin }
$poseparameter vehicle_wheel_rr_height 0 1
$poseparameter vehicle_wheel_rr_spin -180 180 loop 360
$attachment "wheel_rr" "wheel_rr" 0 0 0
$animation height_rr_zero "idle.smd" subtract reference 0
$animation height_rr_full "height_rr.smd" subtract reference 0
$sequence suspension_rr { height_rr_zero height_rr_full blend vehicle_wheel_rr_height 0 1 delta autoplay }
$animation wheelspin_rr "spin_rr.smd" subtract reference 0
$sequence rolling_rr { wheelspin_rr loop fps 30 delta autoplay posecycle vehicle_wheel_rr_spin }
$poseparameter vehicle_steer -1 1
$poseparameter vehicle_action 0 1
$poseparameter vehicle_guage 0 1
$animation steer_left "steer_left.smd" subtract reference 0
$animation steer_right "steer_right.smd" subtract reference 0
$sequence steering { steer_left steer_right blend vehicle_steer -1 1 delta autoplay }
$attachment "vehicle_driver_eyes" "chassis" -13 -8 45 rotate 0 90 0
$attachment "vehicle_feet_passenger0" "chassis" -13 -7 16 rotate 0 90 0
$attachment "vehicle_driver_exit" "chassis" -52 3 4 rotate 0 180 0
$attachment "vehicle_engine" "chassis" 0 58 23
$attachment "headlight_left" "chassis" -25 84 28 rotate 0 90 0
$attachment "headlight_right" "chassis" 25 84 28 rotate 0 90 0
$collisionmodel "collision.smd" { $mass 1180 $inertia 1.0 $damping 0 $rotdamping 0 $concave }
