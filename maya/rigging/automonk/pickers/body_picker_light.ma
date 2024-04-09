//Maya ASCII 2020 scene
//Name: body_picker.ma
//Last modified: Mon, Apr 11, 2022 05:28:32 PM
//Codeset: 1252
requires maya "2020";
currentUnit -l centimeter -a degree -t pal;
fileInfo "application" "maya";
fileInfo "product" "Maya 2020";
fileInfo "version" "2020";
fileInfo "cutIdentifier" "202011110415-b1e20b88e2";
fileInfo "osv" "Microsoft Windows 10 Technical Preview  (Build 18363)\n";
fileInfo "UUID" "98E79B82-4AD0-D43D-6DA3-39ABC7111D5F";
createNode geometryVarGroup -n "Body_PIKR";
	rename -uid "8B03476F-4AAD-F67D-D649-9B9B6673A15F";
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
	setAttr ".bgColor" -type "string" "0.400000006:0.400000006:0.400000006::::::::::::::::::::::::::";
	setAttr ".count" 65;
	setAttr ".data" -type "stringArray" 65 "90:298:0.5:1:0.5" "198:150:0.5:1:0.5" "203:122:1:1:0.5" "204:106:1:1:0.5" "179:82:1:0.5:0.5" "222:65:1:1:0.5" "216:27:0.5:1:0.5" "426:103:0.5:0.5:1" "427:85:0.5:0.5:1" "428:65:0.5:0.5:1" "429:49:0.5:0.5:1" "394:29:0.5:0.5:1" "401:121:0.5:0.5:1" "392:4:0.5:0.5:1" "307:80:0.5:0.5:1" "331:50:0.5:0.75:1" "364:51:0.5:0.75:1" "335:81:0.5:0.5:1" "365:78:0.5:0.5:1" "151:82:1:0.5:0.5" "123:81:1:0.5:0.5" "88:80:1:0.5:0.5" "5:4:1:0.5:0.5" "6:33:1:0.5:0.5" "87:48:1:0.75:0.5" "121:48:1:0.75:0.5" "5:50:1:0.5:0.5" "6:68:1:0.5:0.5" "6:87:1:0.5:0.5" "6:108:1:0.5:0.5" "38:126:1:0.5:0.5" "197:180:1:0.5:0.5" "197:202:1:0.5:0.5" "197:224:1:0.5:0.5" "180:245:1:0.5:0.5" "207:166:1:1:0.5" "265:180:0.5:0.5:1" "265:202:0.5:0.5:1" "264:223:0.5:0.5:1" "263:246:0.5:0.5:1" "300:203:0.5:0.75:1" "297:246:0.5:0.75:1" "153:202:1:0.75:0.5" "151:245:1:0.75:0.5" "172:265:1:1:0.5" "124:281:0.5:1:0.5" "192:6:0.5:1:0.5" "388:220:1:1:0.5" "222:238:1:1:0.5" "205:134:1:1:0.5" "231:82:1:1:0.5" "90:3:1:0.5:0.5" "255:81:0.5:0.5:1" "301:4:0.5:0.5:1" "387:269:0.5:1:0.5" "182:49:1:0.75:0.5" "271:48:0.5:0.75:1" "153:162:1:0.75:0.5" "292:165:0.5:0.75:1" "75:170:1:1:0.5" "328:170:0.5:1:1" "299:31:0.5:1:1" "119:29:1:1:0.5" "1:270:0.6:0.6:0.6" "411:186:1:1:0.5"  ;
	setAttr ".width" -type "Int32Array" 65 294 85 71 70 47 36
		 48 39 38 36 34 69 43 72 23 26 25 22
		 24 22 22 25 77 77 24 26 37 37 38 38
		 42 16 16 16 32 65 16 16 16 29 16 24
		 16 23 138 232 91 87 32 68 20 84 44 84
		 87 24 25 24 25 66 66 66 66 87 57 ;
	setAttr ".height" -type "Int32Array" 65 20 13 8 12 20 13
		 35 12 13 14 12 16 16 21 23 23 22 22
		 24 21 22 25 22 13 25 25 13 13 15 12
		 16 16 16 16 12 9 16 16 16 13 16 14
		 16 13 11 13 18 45 22 12 20 24 21 24
		 49 25 22 25 22 16 16 16 16 49 20 ;
	setAttr ".overlay" -type "stringArray" 65 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".command" -type "stringArray" 65 "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_body(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" c_root_anim\"" "abxPickerSelect \" c_spine_2_anim\"" "abxPickerSelect \" c_spine_3_anim\"" "abxPickerSelect \" r_clavicle_anim\"" "abxPickerSelect \" c_neck_anim_set\"" "abxPickerSelect \" c_head_anim\"" "abxPickerSelect \" l_fingerIndex_3_anim l_fingerIndex_2_anim l_fingerIndex_1_anim l_metacarpalIndex_1_anim\"" "abxPickerSelect \" l_fingerMiddle_3_anim l_fingerMiddle_2_anim l_fingerMiddle_1_anim l_metacarpalMiddle_1_anim\"" "abxPickerSelect \" l_fingerRing_3_anim l_fingerRing_2_anim l_fingerRing_1_anim l_metacarpalRing_1_anim\"" "abxPickerSelect \" l_fingerLittle_3_anim l_fingerLittle_2_anim l_fingerLittle_1_anim l_metacarpalLittle_1_anim\"" "abxPickerSelect \" l_fingerThumb_3_anim l_fingerThumb_2_anim l_fingerThumb_1_anim l_fingerIndex_3_anim l_fingerIndex_2_anim l_fingerIndex_1_anim l_fingerMiddle_3_anim l_fingerMiddle_2_anim l_fingerMiddle_1_anim l_fingerRing_3_anim l_fingerRing_2_anim l_fingerRing_1_anim l_fingerLittle_3_anim l_fingerLittle_2_anim l_fingerLittle_1_anim l_metacarpalMiddle_1_anim l_metacarpalIndex_1_anim l_metacarpalRing_1_anim l_metacarpalLittle_1_anim l_fingers_anim\"" "abxPickerSelect \" l_fingerThumb_3_anim l_fingerThumb_2_anim l_fingerThumb_1_anim\"" "abxPickerSelect \" l_hand_global_anim_set\"" "abxPickerSelect \" l_arm_1_fk_anim\"" "abxPickerSelect \" l_arm_ik_pv_anim\"" "abxPickerSelect \" l_hand_ik_anim\"" "abxPickerSelect \" l_arm_2_fk_anim\"" "abxPickerSelect \" l_hand_fk_anim\"" "abxPickerSelect \" r_arm_1_fk_anim\"" "abxPickerSelect \" r_arm_2_fk_anim\"" "abxPickerSelect \" r_hand_fk_anim\"" "abxPickerSelect \" r_hand_global_anim_set\"" "abxPickerSelect \" r_fingerLittle_3_anim r_fingerLittle_2_anim r_fingerLittle_1_anim r_metacarpalLittle_1_anim r_fingerRing_3_anim r_fingerRing_2_anim r_fingerRing_1_anim r_metacarpalRing_1_anim r_fingerMiddle_3_anim r_fingerMiddle_2_anim r_fingerMiddle_1_anim r_metacarpalMiddle_1_anim r_fingerIndex_3_anim r_fingerIndex_2_anim r_fingerIndex_1_anim r_metacarpalIndex_1_anim r_fingerThumb_3_anim r_fingerThumb_2_anim r_fingerThumb_1_anim r_fingers_anim\"" "abxPickerSelect \" r_hand_ik_anim\"" "abxPickerSelect \" r_arm_ik_pv_anim\"" "abxPickerSelect \" r_fingerLittle_3_anim r_fingerLittle_2_anim r_fingerLittle_1_anim r_metacarpalLittle_1_anim\"" "abxPickerSelect \" r_fingerRing_3_anim r_fingerRing_2_anim r_fingerRing_1_anim r_metacarpalRing_1_anim\"" "abxPickerSelect \" r_fingerMiddle_3_anim r_fingerMiddle_2_anim r_fingerMiddle_1_anim r_metacarpalMiddle_1_anim\"" "abxPickerSelect \" r_fingerIndex_3_anim r_fingerIndex_2_anim r_fingerIndex_1_anim r_metacarpalIndex_1_anim\"" "abxPickerSelect \" r_fingerThumb_3_anim r_fingerThumb_2_anim r_fingerThumb_1_anim\"" "abxPickerSelect \" r_leg_1_fk_anim\"" "abxPickerSelect \" r_leg_2_fk_anim\"" "abxPickerSelect \" r_foot_fk_anim\"" "abxPickerSelect \" r_toes_fk_anim\"" "abxPickerSelect \" c_pelvis_anim\"" "abxPickerSelect \" l_leg_1_fk_anim\"" "abxPickerSelect \" l_leg_2_fk_anim\"" "abxPickerSelect \" l_foot_fk_anim\"" "abxPickerSelect \" l_toes_fk_anim\"" "abxPickerSelect \" l_leg_ik_pv_anim\"" "abxPickerSelect \" l_foot_ik_anim\"" "abxPickerSelect \" r_leg_ik_pv_anim\"" "abxPickerSelect \" r_foot_ik_anim\"" "abxPickerSelect \" c_traj_anim\"" "abxPickerSelect \" c_position_anim\"" "abxPickerSelect \" head_global_anim_set\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_additionnal(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" c_fly_anim\"" "abxPickerSelect \" c_spine_1_anim\"" "abxPickerSelect \" c_shoulders_anim\"" "abxPickerSelect \" r_arm_global_anim_set\"" "abxPickerSelect \" l_clavicle_anim\"" "abxPickerSelect \" l_arm_global_anim_set\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_all(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" r_arm_switch_anim\"" "abxPickerSelect \" l_arm_switch_anim\"" "abxPickerSelect \" r_leg_switch_anim\"" "abxPickerSelect \" l_leg_switch_anim\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_r_leg_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_l_leg_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_l_arm_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_r_arm_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.reset_selected()\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_remains(\\\"\"+$pickrPrefix+\"\\\")\")"  ;
	setAttr ".image" -type "stringArray" 65 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".label" -type "stringArray" 65 "All Body" "Root" "" "Spine 3" "Clavicle" "Neck" "Head" "Index" "Middle" "Ring" "Little" "Fingers All" "Thumb" "Hand All" "FK" "Pv" "IK" "FK" "FK" "FK" "FK" "FK" "Hand All" "Fingers All" "IK" "Pv" "Little" "Ring" "Middle" "Index" "Thumb" "FK" "FK" "FK" "FK" "Pelvis" "FK" "FK" "FK" "FK" "Pv" "IK" "Pv" "IK" "Traj" "Position" "Head All" "Additionnal" "Fly" "Spine 1" "" "Arm All" "Clavicle" "Arm All" "All Body + Facial" "Sw" "Sw" "Sw" "Sw" "Switch IK/FK" "Switch IK/FK" "Switch IK/FK" "Switch IK/FK" "Reset Attributes" "Remains"  ;
	setAttr ".charPrefix" yes;
	setAttr ".pickerScale" 1;
select -ne :time1;
	setAttr ".o" 1;
	setAttr ".unw" 1;
select -ne :hardwareRenderingGlobals;
	setAttr ".otfna" -type "stringArray" 22 "NURBS Curves" "NURBS Surfaces" "Polygons" "Subdiv Surface" "Particles" "Particle Instance" "Fluids" "Strokes" "Image Planes" "UI" "Lights" "Cameras" "Locators" "Joints" "IK Handles" "Deformers" "Motion Trails" "Components" "Hair Systems" "Follicles" "Misc. UI" "Ornaments"  ;
	setAttr ".otfva" -type "Int32Array" 22 0 1 1 1 1 1
		 1 1 1 0 0 0 0 0 0 0 0 0
		 0 0 0 0 ;
	setAttr ".fprt" yes;
select -ne :renderPartition;
	setAttr -s 240 ".st";
select -ne :renderGlobalsList1;
select -ne :defaultShaderList1;
	setAttr -s 24 ".s";
select -ne :postProcessList1;
	setAttr -s 2 ".p";
select -ne :defaultRenderUtilityList1;
	setAttr -s 68 ".u";
select -ne :defaultRenderingList1;
select -ne :defaultTextureList1;
	setAttr -s 2 ".tx";
select -ne :initialShadingGroup;
	setAttr -s 107 ".dsm";
	setAttr ".ro" yes;
	setAttr -s 4 ".gn";
select -ne :initialParticleSE;
	setAttr ".ro" yes;
select -ne :defaultRenderGlobals;
	addAttr -ci true -h true -sn "dss" -ln "defaultSurfaceShader" -dt "string";
	setAttr ".dss" -type "string" "lambert1";
select -ne :defaultResolution;
	setAttr ".w" 1920;
	setAttr ".h" 1080;
	setAttr ".pa" 1;
	setAttr ".dar" 1.7777777910232544;
select -ne :hardwareRenderGlobals;
	setAttr ".ctrs" 256;
	setAttr ".btrs" 512;
select -ne :ikSystem;
	setAttr -s 2 ".sol";
dataStructure -fmt "raw" -as "name=TifLocation:string=Path";
dataStructure -fmt "raw" -as "name=Blur3dMetaData:string=Blur3dValue";
dataStructure -fmt "raw" -as "name=DiffEdge:float=value";
dataStructure -fmt "raw" -as "name=DiffArea:float=value";
dataStructure -fmt "raw" -as "name=Curvature:float=mean:float=gaussian:float=ABS:float=RMS";
dataStructure -fmt "raw" -as "name=Offset:float[3]=value";
// End of body_picker.ma
