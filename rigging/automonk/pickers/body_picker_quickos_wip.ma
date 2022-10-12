//Maya ASCII 2022 scene
//Name: body_picker_quickos_wip.ma
//Last modified: Tue, Oct 11, 2022 06:40:28 PM
//Codeset: 1252
requires maya "2022";
requires "stereoCamera" "10.0";
requires "mtoa" "5.0.0.1";
currentUnit -l centimeter -a degree -t pal;
fileInfo "application" "maya";
fileInfo "product" "Maya 2022";
fileInfo "version" "2022";
fileInfo "cutIdentifier" "202110272215-ad32f8f1e6";
fileInfo "osv" "Windows 10 Pro v1909 (Build: 18363)";
fileInfo "UUID" "5424D290-4E5F-4167-ADDC-8E837FB1FB13";
createNode geometryVarGroup -n "All_PIKR";
	rename -uid "915EA266-4A46-ADE7-C89D-2A80CE59282B";
	addAttr -ci true -sn "bgImage" -ln "bgImage" -dt "string";
	addAttr -ci true -sn "bgColor" -ln "bgColor" -dt "string";
	addAttr -ci true -sn "count" -ln "count" -at "long";
	addAttr -ci true -sn "data" -ln "data" -dt "stringArray";
	addAttr -ci true -sn "width" -ln "width" -dt "Int32Array";
	addAttr -ci true -sn "height" -ln "height" -dt "Int32Array";
	addAttr -ci true -sn "overlay" -ln "overlay" -dt "stringArray";
	addAttr -ci true -sn "command" -ln "command" -dt "stringArray";
	addAttr -ci true -sn "image" -ln "image" -dt "stringArray";
	addAttr -ci true -sn "label" -ln "label" -dt "stringArray";
	addAttr -ci true -sn "charPrefix" -ln "charPrefix" -min 0 -max 1 -at "bool";
	addAttr -ci true -sn "mirrorPicker" -ln "mirrorPicker" -min 0 -max 1 -at "bool";
	addAttr -ci true -sn "pickerScale" -ln "pickerScale" -at "float";
	setAttr ".bgImage" -type "string" "";
	setAttr ".bgColor" -type "string" "0.400000006:0.400000006:0.400000006::::::::::::::::::::::::::::::::";
	setAttr ".count" 108;
	setAttr ".data" -type "stringArray" 108 "142:342:0.5:1:0.5" "244:171:0.5:1:0.5" "255:138:1:1:0.5" "253:120:1:1:0.5" "204:93:1:0.5:0.5" "261:79:1:1:0.5" "258:41:0.5:1:0.5" "522:194:0.5:0.5:1" "524:179:0.5:0.5:1" "529:162:0.5:0.5:1" "531:145:0.5:0.5:1" "498:28:0.5:0.5:1" "519:215:0.5:0.5:1" "493:3:0.5:0.5:1" "377:115:0.5:0.5:1" "375:37:0.5:0.75:1" "443:38:0.5:0.75:1" "419:117:0.5:0.5:1" "455:111:0.5:0.5:1" "172:125:1:0.5:0.5" "141:120:1:0.5:0.5" "103:122:1:0.5:0.5" "5:4:1:0.5:0.5" "6:33:1:0.5:0.5" "105:34:1:0.75:0.5" "154:41:1:0.75:0.5" "1:147:1:0.5:0.5" "0:168:1:0.5:0.5" "0:189:1:0.5:0.5" "0:211:1:0.5:0.5" "21:228:1:0.5:0.5" "234:200:1:0.5:0.5" "235:227:1:0.5:0.5" "237:251:1:0.5:0.5" "234:282:1:0.5:0.5" "257:190:1:1:0.5" "324:213:0.5:0.5:1" "323:234:0.5:0.5:1" "324:253:0.5:0.5:1" "329:279:0.5:0.5:1" "387:233:0.5:0.75:1" "388:278:0.5:0.75:1" "182:246:1:0.75:0.5" "169:278:1:0.75:0.5" "220:307:1:1:0.5" "177:324:0.5:1:0.5" "227:17:0.5:1:0.5" "483:315:1:1:0.5" "272:281:1:1:0.5" "256:156:1:1:0.5" "259:97:1:1:0.5" "90:3:1:0.5:0.5" "316:93:0.5:0.5:1" "380:2:0.5:0.5:1" "174:89:1:0.75:0.5" "362:90:0.5:0.75:1" "206:194:1:0.75:0.5" "353:182:0.5:0.75:1" "161:223:1:1:0.5" "353:209:0.5:1:1" "390:94:0.5:1:1" "104:91:1:1:0.5" "5:307:0.6:0.6:0.6" "506:279:1:1:0.5" "427:149:0.5:0.5:1" "445:144:0.5:0.5:1" "464:146:0.5:0.5:1" "484:143:0.5:0.5:1" "427:165:0.5:0.5:1" "444:162:0.5:0.5:1" "465:162:0.5:0.5:1" "484:163:0.5:0.5:1" "428:181:0.5:0.5:1" "445:180:0.5:0.5:1" "463:178:0.5:0.5:1" "480:179:0.5:0.5:1" "429:199:0.5:0.5:1" "453:200:0.5:0.5:1" "470:198:0.5:0.5:1" "489:197:0.5:0.5:1" "462:224:0.5:0.5:1" "494:231:0.5:0.5:1" "43:148:1:0.5:0.5" "61:150:1:0.5:0.5" "79:148:1:0.5:0.5" "98:151:1:0.5:0.5" "44:165:1:0.5:0.5" "60:165:1:0.5:0.5" "78:164:1:0.5:0.5" "96:166:1:0.5:0.5" "45:185:1:0.5:0.5" "59:185:1:0.5:0.5" "75:184:1:0.5:0.5" "96:186:1:0.5:0.5" "42:208:1:0.5:0.5" "58:204:1:0.5:0.5" "77:205:1:0.5:0.5" "95:211:1:0.5:0.5" "77:228:1:0.5:0.5" "95:226:1:0.5:0.5" "116:230:1:0.5:0.5" "439:224:0.5:0.5:1" "5:63:0.6:0.6:0.6" "6:80:.6:.6:.6" "8:107:0.6:0.6:0.6" "493:62:0.6:0.6:0.6" "493:83:0.6:0.6:0.6" "496:106:0.6:0.6:0.6"  ;
	setAttr ".width" -type "Int32Array" 108 294 85 71 70 47 36
		 48 39 38 36 34 69 43 72 23 26 25 22
		 24 22 22 25 77 77 24 26 37 37 38 38
		 42 16 16 16 32 63 16 16 16 29 16 24
		 16 23 138 232 91 87 32 68 54 84 44 84
		 24 25 24 25 66 66 66 66 87 57 12 12
		 12 12 12 12 12 12 12 12 12 12 12 12
		 12 12 12 12 12 12 12 12 12 12 12 12
		 12 12 12 12 12 12 12 12 12 12 12 12
		 76 75 75 76 75 75 ;
	setAttr ".height" -type "Int32Array" 108 20 13 13 12 20 13
		 35 12 13 14 12 16 16 21 23 23 22 22
		 24 21 22 25 22 13 25 25 13 13 15 12
		 16 16 16 16 12 13 16 16 16 13 16 14
		 16 13 11 13 18 45 22 12 17 24 21 24
		 25 22 25 22 16 16 16 16 49 20 13 13
		 13 13 13 13 13 13 13 13 13 13 13 13
		 13 13 13 13 13 13 13 13 13 13 13 13
		 13 13 13 13 13 13 13 13 13 13 13 13
		 14 18 18 14 18 18 ;
	setAttr ".overlay" -type "stringArray" 108 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".command" -type "stringArray" 108 "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_body(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" c_root_anim\"" "abxPickerSelect \" c_spine_2_anim\"" "abxPickerSelect \" c_spine_3_anim\"" "abxPickerSelect \" r_clavicle_anim\"" "abxPickerSelect \" c_neck_anim_set\"" "abxPickerSelect \" c_head_anim\"" "abxPickerSelect \" l_fingerIndex_3_anim l_fingerIndex_2_anim l_fingerIndex_1_anim l_metacarpalIndex_1_anim\"" "abxPickerSelect \" l_fingerMiddle_3_anim l_fingerMiddle_2_anim l_fingerMiddle_1_anim l_metacarpalMiddle_1_anim\"" "abxPickerSelect \" l_fingerRing_3_anim l_fingerRing_2_anim l_fingerRing_1_anim l_metacarpalRing_1_anim\"" "abxPickerSelect \" l_fingerLittle_3_anim l_fingerLittle_2_anim l_fingerLittle_1_anim l_metacarpalLittle_1_anim\"" "abxPickerSelect \" l_fingerThumb_3_anim l_fingerThumb_2_anim l_fingerThumb_1_anim l_fingerIndex_3_anim l_fingerIndex_2_anim l_fingerIndex_1_anim l_fingerMiddle_3_anim l_fingerMiddle_2_anim l_fingerMiddle_1_anim l_fingerRing_3_anim l_fingerRing_2_anim l_fingerRing_1_anim l_fingerLittle_3_anim l_fingerLittle_2_anim l_fingerLittle_1_anim l_metacarpalMiddle_1_anim l_metacarpalIndex_1_anim l_metacarpalRing_1_anim l_metacarpalLittle_1_anim l_fingers_anim\"" "abxPickerSelect \" l_fingerThumb_3_anim l_fingerThumb_2_anim l_fingerThumb_1_anim\"" "abxPickerSelect \" l_hand_global_anim_set\"" "abxPickerSelect \" l_arm_1_fk_anim\"" "abxPickerSelect \" l_arm_ik_pv_anim\"" "abxPickerSelect \" l_hand_ik_anim\"" "abxPickerSelect \" l_arm_2_fk_anim\"" "abxPickerSelect \" l_hand_fk_anim\"" "abxPickerSelect \" r_arm_1_fk_anim\"" "abxPickerSelect \" r_arm_2_fk_anim\"" "abxPickerSelect \" r_hand_fk_anim\"" "abxPickerSelect \" r_hand_global_anim_set\"" "abxPickerSelect \" r_fingerLittle_3_anim r_fingerLittle_2_anim r_fingerLittle_1_anim r_metacarpalLittle_1_anim r_fingerRing_3_anim r_fingerRing_2_anim r_fingerRing_1_anim r_metacarpalRing_1_anim r_fingerMiddle_3_anim r_fingerMiddle_2_anim r_fingerMiddle_1_anim r_metacarpalMiddle_1_anim r_fingerIndex_3_anim r_fingerIndex_2_anim r_fingerIndex_1_anim r_metacarpalIndex_1_anim r_fingerThumb_3_anim r_fingerThumb_2_anim r_fingerThumb_1_anim r_fingers_anim\"" "abxPickerSelect \" r_hand_ik_anim\"" "abxPickerSelect \" r_arm_ik_pv_anim\"" "abxPickerSelect \" r_fingerLittle_3_anim r_fingerLittle_2_anim r_fingerLittle_1_anim r_metacarpalLittle_1_anim\"" "abxPickerSelect \" r_fingerRing_3_anim r_fingerRing_2_anim r_fingerRing_1_anim r_metacarpalRing_1_anim\"" "abxPickerSelect \" r_fingerMiddle_3_anim r_fingerMiddle_2_anim r_fingerMiddle_1_anim r_metacarpalMiddle_1_anim\"" "abxPickerSelect \" r_fingerIndex_3_anim r_fingerIndex_2_anim r_fingerIndex_1_anim r_metacarpalIndex_1_anim\"" "abxPickerSelect \" r_fingerThumb_3_anim r_fingerThumb_2_anim r_fingerThumb_1_anim\"" "abxPickerSelect \" r_leg_1_fk_anim\"" "abxPickerSelect \" r_leg_2_fk_anim\"" "abxPickerSelect \" r_foot_fk_anim\"" "abxPickerSelect \" r_toes_fk_anim\"" "abxPickerSelect \" c_pelvis_anim\"" "abxPickerSelect \" l_leg_1_fk_anim\"" "abxPickerSelect \" l_leg_2_fk_anim\"" "abxPickerSelect \" l_foot_fk_anim\"" "abxPickerSelect \" l_toes_fk_anim\"" "abxPickerSelect \" l_leg_ik_pv_anim\"" "abxPickerSelect \" l_foot_ik_anim\"" "abxPickerSelect \" r_leg_ik_pv_anim\"" "abxPickerSelect \" r_foot_ik_anim\"" "abxPickerSelect \" c_traj_anim\"" "abxPickerSelect \" c_position_anim\"" "abxPickerSelect \" head_global_anim_set\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_additionnal(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" c_fly_anim\"" "abxPickerSelect \" c_spine_1_anim\"" "abxPickerSelect \" c_shoulders_anim\"" "abxPickerSelect \" r_arm_global_anim_set\"" "abxPickerSelect \" l_clavicle_anim\"" "abxPickerSelect \" l_arm_global_anim_set\"" "abxPickerSelect \" r_arm_switch_anim\"" "abxPickerSelect \" l_arm_switch_anim\"" "abxPickerSelect \" r_leg_switch_anim\"" "abxPickerSelect \" l_leg_switch_anim\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_r_leg_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_l_leg_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_l_arm_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_r_arm_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.reset_selected()\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_remains(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \" r_fingerIndex_1_anim\"" "abxPickerSelect \" r_metacarpalIndex_1_anim\"" "abxPickerSelect \" r_fingerThumb_3_anim\"" "abxPickerSelect \" r_fingerThumb_2_anim\"" "abxPickerSelect \" r_fingerThumb_1_anim\"" "abxPickerSelect \"\"" "abxPickerToggle \" r_arm_switch_anim\" \" MiddleDisplay\"" "abxPickerToggle \" r_arm_switch_anim\" \" ExtremesDisplay\"" "abxPickerToggle \" r_arm_switch_anim\" \" SubAnimsDisplay\"" "abxPickerToggle \" l_arm_switch_anim\" \" MiddleDisplay\"" "abxPickerToggle \" l_arm_switch_anim\" \" ExtremesDisplay\"" "abxPickerToggle \" l_arm_switch_anim\" \" SubAnimsDisplay\""  ;
	setAttr ".image" -type "stringArray" 108 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".label" -type "stringArray" 108 "All Body" "Root" "Spine 2" "Spine 3" "Clavicle" "Neck" "Head" "Index" "Middle" "Ring" "Little" "Fingers All" "Thumb" "Hand All" "FK" "Pv" "IK" "FK" "FK" "FK" "FK" "FK" "Hand All" "Fingers All" "IK" "Pv" "Little" "Ring" "Middle" "Index" "Thumb" "FK" "FK" "FK" "FK" "Pelvis" "FK" "FK" "FK" "FK" "Pv" "IK" "Pv" "IK" "Traj" "Position" "Head All" "Additionnal" "Fly" "Spine 1" "Shoulders" "Arm All" "Clavicle" "Arm All" "Sw" "Sw" "Sw" "Sw" "Switch IK/FK" "Switch IK/FK" "Switch IK/FK" "Switch IK/FK" "Reset Attributes" "Remains" "m" "1" "2" "3" "m" "1" "2" "3" "m" "1" "2" "3" "m" "1" "2" "3" "2" "3" "3" "2" "1" "m" "3" "2" "1" "m" "3" "2" "1" "m" "3" "2" "1" "m" "3" "2" "1" "1" "Middle" "Extremes" "SubAnims" "Middle" "Extremes" "SubAnims"  ;
	setAttr ".charPrefix" yes;
	setAttr ".pickerScale" 1;
select -ne :time1;
	setAttr ".o" 7;
	setAttr ".unw" 7;
select -ne :hardwareRenderingGlobals;
	setAttr ".otfna" -type "stringArray" 22 "NURBS Curves" "NURBS Surfaces" "Polygons" "Subdiv Surface" "Particles" "Particle Instance" "Fluids" "Strokes" "Image Planes" "UI" "Lights" "Cameras" "Locators" "Joints" "IK Handles" "Deformers" "Motion Trails" "Components" "Hair Systems" "Follicles" "Misc. UI" "Ornaments"  ;
	setAttr ".otfva" -type "Int32Array" 22 0 1 1 1 1 1
		 1 1 1 0 0 0 0 0 0 0 0 0
		 0 0 0 0 ;
	setAttr ".fprt" yes;
select -ne :renderPartition;
	setAttr -s 36 ".st";
select -ne :renderGlobalsList1;
select -ne :defaultShaderList1;
	setAttr -s 32 ".s";
select -ne :postProcessList1;
	setAttr -s 2 ".p";
select -ne :defaultRenderUtilityList1;
	setAttr -s 32 ".u";
select -ne :defaultRenderingList1;
	setAttr -s 16 ".r";
select -ne :defaultTextureList1;
	setAttr -s 4 ".tx";
select -ne :initialShadingGroup;
	setAttr -s 62 ".dsm";
	setAttr ".ro" yes;
select -ne :initialParticleSE;
	setAttr ".ro" yes;
select -ne :defaultRenderGlobals;
	addAttr -ci true -h true -sn "dss" -ln "defaultSurfaceShader" -dt "string";
	setAttr ".ren" -type "string" "arnold";
	setAttr ".dss" -type "string" "lambert1";
select -ne :defaultResolution;
	setAttr ".w" 1920;
	setAttr ".h" 1080;
	setAttr ".pa" 1;
	setAttr ".dar" 1.7777777910232544;
select -ne :defaultColorMgtGlobals;
	setAttr ".cfe" yes;
	setAttr ".cfp" -type "string" "<MAYA_RESOURCES>/OCIO-configs/Maya-legacy/config.ocio";
	setAttr ".vtn" -type "string" "sRGB gamma (legacy)";
	setAttr ".vn" -type "string" "sRGB gamma";
	setAttr ".dn" -type "string" "legacy";
	setAttr ".wsn" -type "string" "scene-linear Rec 709/sRGB";
	setAttr ".ovt" no;
	setAttr ".povt" no;
	setAttr ".otn" -type "string" "sRGB gamma (legacy)";
	setAttr ".potn" -type "string" "sRGB gamma (legacy)";
select -ne :hardwareRenderGlobals;
	setAttr ".ctrs" 256;
	setAttr ".btrs" 512;
select -ne :ikSystem;
	setAttr -s 2 ".sol";
dataStructure -fmt "raw" -as "name=mapManager_suelo:string=value";
dataStructure -fmt "raw" -as "name=notes_groundC_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_grass_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=Offset:float[3]=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane6:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane1:string=value";
dataStructure -fmt "raw" -as "name=mapManager_juneBackYard:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesMountainsGrass_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_groundWoods_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=idStructure:int32=ID";
dataStructure -fmt "raw" -as "name=notes_mountains_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchE_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_suelo:string=value";
dataStructure -fmt "raw" -as "name=mapManager_base_right:string=value";
dataStructure -fmt "raw" -as "name=notes_widlPatchB_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchA_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_slopes_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_baseLeaves:string=value";
dataStructure -fmt "raw" -as "name=notes_snapshot_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchF_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchG_parShape:string=value";
dataStructure -fmt "raw" -as "name=TifLocation:string=Path";
dataStructure -fmt "raw" -as "name=mapManager_baseLeaves:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane5:string=value";
dataStructure -fmt "raw" -as "name=notes_bushes_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_grass_c_geo:string=value";
dataStructure -fmt "raw" -as "name=mapManager_snapshot_CombinedGrass:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchH_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_ground:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchDegraded_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_groundD_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane4:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane3:string=value";
dataStructure -fmt "raw" -as "name=mapManager_degraded:string=value";
dataStructure -fmt "raw" -as "name=notes_trees_left1:string=value";
dataStructure -fmt "raw" -as "name=mapManager_snapshot_floor:string=value";
dataStructure -fmt "raw" -as "name=mapManager_trees_left1:string=value";
dataStructure -fmt "raw" -as "name=notes_groundA_parShape:string=value";
dataStructure -fmt "raw" -as "name=OffStruct:float=Offset";
dataStructure -fmt "raw" -as "name=notes_ground:string=value";
dataStructure -fmt "raw" -as "name=notes_baseScatter:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchD_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassesCenter_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_ground_c_geo:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane3:string=value";
dataStructure -fmt "raw" -as "name=DiffArea:float=value";
dataStructure -fmt "raw" -as "name=mapManager_grass_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchA_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchB_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassB_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_floorOrangeConcrete_c_geo:string=value";
dataStructure -fmt "raw" -as "name=notes_ground_c_geo:string=value";
dataStructure -fmt "raw" -as "name=notes_snapshot_floor:string=value";
dataStructure -fmt "raw" -as "name=mapManager_floorOrangeConcrete_c_geo:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchD_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_grass_c_geo:string=value";
dataStructure -fmt "raw" -as "name=mapManager_base_left:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassD_Combined:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesMountainsGrass_Combined:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane5:string=value";
dataStructure -fmt "raw" -as "name=notes_polySurface56:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassA_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassC_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_degraded:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane4:string=value";
dataStructure -fmt "raw" -as "name=mapManager_polySurface56:string=value";
dataStructure -fmt "raw" -as "name=notes_grassJuneBackYard_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassC_Combined:string=value";
dataStructure -fmt "raw" -as "name=keyValueStructure:string=value";
dataStructure -fmt "raw" -as "name=mapManager_baseScatter:string=value";
dataStructure -fmt "raw" -as "name=notes_base_hojas:string=value";
dataStructure -fmt "raw" -as "name=notes_decayLeaves_parShape:string=value";
dataStructure -fmt "raw" -as "name=Blur3dMetaData:string=Blur3dValue";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassB_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_right_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_grassBase:string=value";
dataStructure -fmt "raw" -as "name=IdStruct:int32=ID";
dataStructure -fmt "raw" -as "name=mapManager_base_hojas:string=value";
dataStructure -fmt "raw" -as "name=notes_base_right:string=value";
dataStructure -fmt "raw" -as "name=Curvature:float=mean:float=gaussian:float=ABS:float=RMS";
dataStructure -fmt "raw" -as "name=notes_baseScatt:string=value";
dataStructure -fmt "raw" -as "name=notes_base_left:string=value";
dataStructure -fmt "raw" -as "name=notes_decayLeavesCarousel_parShape:string=value";
dataStructure -fmt "raw" -as "name=OrgStruct:float[3]=Origin Point";
dataStructure -fmt "raw" -as "name=notes_pPlane2:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchC_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_baseScatt:string=value";
dataStructure -fmt "raw" -as "name=notes_left_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassA_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_snapshot_CombinedGrass:string=value";
dataStructure -fmt "raw" -as "name=DiffEdge:float=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane2:string=value";
dataStructure -fmt "raw" -as "name=notes_groundB_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_trees_left:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane6:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane1:string=value";
dataStructure -fmt "raw" -as "name=externalContentTablZ:string=nodZ:string=key:string=upath:uint32=upathcrc:string=rpath:string=roles";
dataStructure -fmt "raw" -as "name=notes_ferns_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassD_Combined:string=value";
dataStructure -fmt "raw" -as "name=mapManager_grassBase:string=value";
dataStructure -fmt "raw" -as "name=notes_trees_left:string=value";
dataStructure -fmt "raw" -as "name=mapManager_groundWoods_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=mapManager_snapshot_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchC_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_juneBackYard:string=value";
dataStructure -fmt "raw" -as "name=notes_trees_parShape:string=value";
// End of body_picker_quickos_wip.ma
