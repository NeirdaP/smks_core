//Maya ASCII 2020 scene
//Name: facial_picker.ma
//Last modified: Mon, Apr 04, 2022 11:35:18 PM
//Codeset: 1252
requires maya "2020";
currentUnit -l centimeter -a degree -t pal;
fileInfo "application" "maya";
fileInfo "product" "Maya 2020";
fileInfo "version" "2020";
fileInfo "cutIdentifier" "202011110415-b1e20b88e2";
fileInfo "osv" "Microsoft Windows 10 Technical Preview  (Build 18363)\n";
fileInfo "UUID" "BD09D6FB-4F24-9FCB-BD0A-49AF634EE415";
createNode geometryVarGroup -n "Face_PIKR";
	rename -uid "2F5D3466-410D-71C7-E048-269EB7F854E3";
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
	setAttr ".bgColor" -type "string" "0.400000006:0.400000006:0.400000006::::::::::::::::::::::::";
	setAttr ".count" 63;
	setAttr ".data" -type "stringArray" 63 "5:303:0.5:1:0.5" "181:270:1:1:0.5" "171:190:1:1:0.5" "182:145:1:1:.5" "189:251:1:1:0.5" "231:249:0.5:0.5:1" "229:146:0.5:0.5:1" "140:146:1:0.5:0.5" "141:252:1:0.5:0.5" "279:194:0.5:0.5:1" "267:63:0.5:0.5:1" "79:59:1:0.5:0.5" "239:6:0.5:0.5:1" "239:23:0.5:0.5:1" "284:24:0.5:0.5:1" "326:22:0.5:0.5:1" "101:23:1:0.5:0.5" "145:24:1:0.5:0.5" "59:22:1:0.5:0.5" "348:59:0.5:0.5:1" "11:56:1:0.5:0.5" "189:86:1:1:.5" "223:111:0.5:0.5:1" "161:112:1:0.5:0.5" "84:44:1:0.5:0.5" "379:161:0.5:1:0.5" "1:215:.5:1:.5" "171:176:1:1:1" "171:224:1:1:1" "82:80:1:0.5:0.5" "273:45:0.5:0.5:1" "272:83:0.5:0.5:1" "169:59:1:1:.5" "57:5:1:0.5:0.5" "102:195:1:0.5:0.5" "161:275:1:1:0.5" "196:208:1:1:0.5" "15:238:1:1:0.5" "16:257:1:1:0.5" "22:276:1:1:0.5" "38:158:1:0.5:0.5" "315:161:0.5:0.5:1" "200:159:1:1:0.5" "242:160:0.5:0.5:1" "154:162:1:0.5:0.5" "262:199:0.5:0.5:1" "133:201:1:0.5:0.5" "152:238:1:0.5:0.5" "242:235:0.5:0.5:1" "200:238:1:1:0.5" "16:106:1:0.5:0.5" "315:108:0.5:0.5:1" "332:184:0.5:0.5:1" "60:183:1:0.5:0.5" "247:118:0.5:0.5:1" "148:118:1:0.5:0.5" "228:274:1:1:0.5" "167:7:1:1:.5" "347:7:0.5:0.5:1" "6:4:1:0.5:0.5" "403:3:.5:1:.5" "402:56:0.5:1:0.5" "403:109:0.5:1:0.5"  ;
	setAttr ".width" -type "Int32Array" 63 463 45 64 40 31 34
		 35 34 34 23 55 51 106 16 16 16 16 16
		 16 37 37 28 21 21 45 90 79 66 66 43
		 41 41 66 106 23 17 16 51 52 38 42 37
		 9 9 9 9 9 9 9 9 62 62 9 9
		 9 9 17 66 44 43 65 65 65 ;
	setAttr ".height" -type "Int32Array" 63 13 22 17 11 14 16
		 10 13 13 22 17 18 14 16 16 16 16 16
		 16 33 33 52 22 21 13 140 17 12 12 11
		 15 16 16 14 22 15 13 14 14 15 22 20
		 10 10 10 10 10 10 10 10 15 15 10 10
		 10 10 15 16 32 32 48 48 48 ;
	setAttr ".overlay" -type "stringArray" 63 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".command" -type "stringArray" 63 "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_facial(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" facial:c_jaw_bs_anim\"" "abxPickerSelect \" facial:c_mouth_bs_anim\"" "abxPickerSelect \" facial:c_lipHigh_bs_anim\"" "abxPickerSelect \" facial:c_lipLow_bs_anim\"" "abxPickerSelect \" facial:l_lipLow_bs_anim\"" "abxPickerSelect \" facial:l_lipHigh_bs_anim\"" "abxPickerSelect \" facial:r_lipHigh_bs_anim\"" "abxPickerSelect \" facial:r_lipLow_bs_anim\"" "abxPickerSelect \" facial:l_corner_bs_anim\"" "abxPickerSelect \" l_eye_anim\"" "abxPickerSelect \" r_eye_anim\"" "abxPickerSelect \" facial:l_brow_bs_anim\"" "abxPickerSelect \" facial:l_browIn_bs_anim\"" "abxPickerSelect \" facial:l_browMid_bs_anim\"" "abxPickerSelect \" facial:l_browOut_bs_anim\"" "abxPickerSelect \" facial:r_browMid_bs_anim\"" "abxPickerSelect \" facial:r_browIn_bs_anim\"" "abxPickerSelect \" facial:r_browOut_bs_anim\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_l_eye(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_r_eye(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" facial:nose_skin_anim\"" "abxPickerSelect \" facial:l_snear_bs_anim\"" "abxPickerSelect \" facial:r_snear_bs_anim\"" "abxPickerSelect \" facial:r_lidHigh_skin_anim\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_mouth_all(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" c_tongue_anim_set\"" "abxPickerSelect \" c_teethHigh_anim\"" "abxPickerSelect \" c_teethLow_anim\"" "abxPickerSelect \" facial:r_lidLow_skin_anim\"" "abxPickerSelect \" facial:l_lidHigh_skin_anim\"" "abxPickerSelect \" facial:l_lidLow_skin_anim\"" "abxPickerSelect \" c_eye_anim\"" "abxPickerSelect \" facial:r_brow_bs_anim\"" "abxPickerSelect \" facial:r_corner_bs_anim\"" "abxPickerSelect \" facial:jaw_skin_anim\"" "abxPickerSelect \" facial:mouth_skin_anim\"" "abxPickerSelect \" c_tongue_1_anim\"" "abxPickerSelect \" c_tongue_2_anim\"" "abxPickerSelect \" c_tongue_tip_anim\"" "abxPickerSelect \" facial:r_cheek_bs_anim\"" "abxPickerSelect \" facial:l_cheek_bs_anim\"" "abxPickerSelect \" facial:c_lipHigh_skin_anim\"" "abxPickerSelect \" facial:l_lipHigh_skin_anim\"" "abxPickerSelect \" facial:r_lipHigh_skin_anim\"" "abxPickerSelect \" facial:l_corner_skin_anim\"" "abxPickerSelect \" facial:r_corner_skin_anim\"" "abxPickerSelect \" facial:r_lipLow_skin_anim\"" "abxPickerSelect \" facial:l_lipLow_skin_anim\"" "abxPickerSelect \" facial:c_lipLow_skin_anim\"" "abxPickerSelect \" facial:r_cheekbone_bs_anim\"" "abxPickerSelect \" facial:l_cheekbone_bs_anim\"" "abxPickerSelect \" facial:l_cheek_bs_anim\"" "abxPickerSelect \" facial:l_cheek_bs_anim\"" "abxPickerSelect \" facial:l_nostril_skin_anim\"" "abxPickerSelect \" facial:r_nostril_skin_anim\"" "abxPickerSelect \" facial:jaw_retain_skin_anim\"" "abxPickerSelect \" facial:c_brows_skin_anim\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_l_brow(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_r_brow(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_brows_all(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_eyes_all(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_nose_all(\\\"\"+$pickrPrefix+\"\\\")\")"  ;
	setAttr ".image" -type "stringArray" 63 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".label" -type "stringArray" 63 "All Facial" "Jaw" "Mouth" "" "" "" "" "" "" "" "Eye Aim" "Eye Aim" "Brow" "" "" "" "" "" "" "Eye All" "Eye All" "" "" "" "LidHigh" "Mouth All" "Tongue All" "UpTeeth" "LowTeeth" "LidLow" "LidHigh" "LidLow" "Eyes Aim" "Brow" "" "" "" "Tongue 1" "Tongue 2" "Tip" "Cheek" "Cheek" "" "" "" "" "" "" "" "" "Cheekbone" "Cheekbone" "" "" "" "" "" "Brows" "Brow All" "Brow All" "Brows All" "Eyes All" "Nose All"  ;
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
	setAttr -s 33 ".st";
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
	setAttr -s 4 ".sol";
// End of facial_picker.ma
