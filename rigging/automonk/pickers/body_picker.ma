//Maya ASCII 2022 scene
//Name: body_picker_quickos.ma
//Last modified: Sat, Oct 15, 2022 12:36:07 PM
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
fileInfo "UUID" "4E9F24AA-4863-42AA-E33E-06AEC1FE1CA8";
createNode geometryVarGroup -n "All_PIKR";
	rename -uid "7E44FBFC-4AEB-00CC-CAA6-FE89D0213823";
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
	setAttr ".bgColor" -type "string" "0.400000006:0.400000006:0.400000006::::::::::::::::::::::::::::::::::::::::";
	setAttr ".count" 201;
	setAttr ".data" -type "stringArray" 201 "106:490:0.5:1:0.5" "242:183:0.5:1:0.5" "249:135:1:1:0.5" "246:108:1:1:0.5" "210:83:1:0.5:0.5" "267:64:1:1:0.5" "260:23:0.5:1:0.5" "466:223:0.5:0.5:1" "466:205:0.5:0.5:1" "465:189:0.5:0.5:1" "464:174:0.5:0.5:1" "469:271:0.5:0.5:1" "465:243:0.5:0.5:1" "468:287:0.5:0.5:1" "396:121:0.5:0.5:1" "482:75:0.5:0.75:1" "547:72:0.5:0.75:1" "477:121:0.5:0.5:1" "546:118:0.5:0.5:1" "154:114:1:0.5:0.5" "95:114:1:0.5:0.5" "5:112:1:0.5:0.5" "4:280:1:0.5:0.5" "4:265:1:0.5:0.5" "6:70:1:0.75:0.5" "98:77:1:0.75:0.5" "71:173:1:0.5:0.5" "72:190:1:0.5:0.5" "73:207:1:0.5:0.5" "72:224:1:0.5:0.5" "73:241:1:0.5:0.5" "257:243:1:0.5:0.5" "261:302:1:0.5:0.5" "253:380:1:0.5:0.5" "223:394:1:0.5:0.5" "254:198:1:1:0.5" "290:243:0.5:0.5:1" "291:301:0.5:0.5:1" "289:380:0.5:0.5:1" "319:393:0.5:0.5:1" "350:306:0.5:0.75:1" "347:380:0.5:0.75:1" "198:305:1:0.75:0.5" "191:378:1:0.75:0.5" "222:459:1:1:0.5" "179:474:0.5:1:0.5" "234:2:0.5:1:0.5" "495:464:1:1:0.5" "275:434:1:1:0.5" "246:163:1:1:0.5" "259:84:1:1:0.5" "3:3:1:0.5:0.5" "315:80:0.5:0.5:1" "386:3:0.5:0.5:1" "173:79:1:0.75:0.5" "373:78:0.5:0.75:1" "255:215:1:0.75:0.5" "287:215:0.5:0.75:1" "223:307:1:1:0.5" "315:306:0.5:1:1" "455:96:0.5:1:1" "76:96:1:1:0.5" "4:460:0.6:0.6:0.6" "428:466:1:1:0.5" "509:175:0.5:0.5:1" "530:175:0.5:0.5:1" "544:176:0.5:0.5:1" "559:176:0.5:0.5:1" "510:191:0.5:0.5:1" "533:192:0.5:0.5:1" "547:190:0.5:0.5:1" "562:191:0.5:0.5:1" "511:206:0.5:0.5:1" "534:208:0.5:0.5:1" "548:208:0.5:0.5:1" "563:207:0.5:0.5:1" "510:224:0.5:0.5:1" "531:225:0.5:0.5:1" "547:224:0.5:0.5:1" "563:223:0.5:0.5:1" "527:244:0.5:0.5:1" "542:245:0.5:0.5:1" "3:172:1:0.5:0.5" "18:172:1:0.5:0.5" "112:22:1:0.75:0.5" "56:173:1:0.5:0.5" "3:190:1:0.5:0.5" "18:190:1:0.5:0.5" "34:190:1:0.5:0.5" "57:189:1:0.5:0.5" "3:206:1:0.5:0.5" "19:207:1:0.5:0.5" "35:207:1:0.5:0.5" "56:206:1:0.5:0.5" "2:223:1:0.5:0.5" "19:223:1:0.5:0.5" "36:224:1:0.5:0.5" "55:223:1:0.5:0.5" "24:243:1:0.5:0.5" "41:242:1:0.5:0.5" "57:243:1:0.5:0.5" "512:246:0.5:0.5:1" "198:23:0.6:0.6:0.6" "199:39:0.6:0.6:0.6" "201:57:0.6:0.6:0.6" "324:23:0.6:0.6:0.6" "325:41:0.6:0.6:0.6" "325:58:0.6:0.6:0.6" "136:409:1:0.5:0.5" "288:410:0.5:0.5:1" "126:23:1:0.75:0.5" "140:23:1:0.75:0.5" "154:23:1:0.75:0.5" "169:22:1:0.75:0.5" "84:23:1:0.75:0.5" "70:23:1:0.75:0.5" "55:22:1:0.75:0.5" "40:22:1:0.75:0.5" "25:22:1:0.75:0.5" "182:37:1:0.75:0.5" "110:39:1:0.75:0.5" "85:40:1:0.75:0.5" "19:40:1:0.75:0.5" "53:53:1:0.5:0.5" "138:54:1:0.5:0.5" "93:55:1:0.5:0.5" "400:24:0.5:0.75:1" "415:24:0.5:0.75:1" "431:24:0.5:0.75:1" "447:24:0.5:0.75:1" "463:24:0.5:0.75:1" "494:22:0.5:0.75:1" "510:22:0.5:0.75:1" "524:22:0.5:0.75:1" "539:22:0.5:0.75:1" "554:22:0.5:0.75:1" "489:37:0.5:0.75:1" "567:36:0.5:0.75:1" "470:38:0.5:0.75:1" "393:38:0.5:0.75:1" "477:55:0.5:0.5:1" "425:52:0.5:0.5:1" "520:52:0.5:0.5:1" "408:207:0.5:0.75:1" "409:224:0.5:0.75:1" "409:240:0.5:0.75:1" "410:256:0.5:0.75:1" "409:272:0.5:0.75:1" "406:310:0.5:0.75:1" "406:327:0.5:0.75:1" "406:342:0.5:0.75:1" "406:358:0.5:0.75:1" "406:375:0.5:0.75:1" "422:379:0.5:0.5:1" "428:294:0.5:0.5:1" "421:195:0.5:0.5:1" "424:276:0.5:0.5:1" "423:239:0.5:0.5:1" "157:374:1:0.75:0.5" "157:359:1:0.75:0.5" "158:342:1:0.75:0.5" "158:326:1:0.75:0.5" "157:309:1:0.75:0.5" "143:381:1:0.5:0.5" "140:301:1:0.5:0.5" "143:187:1:0.5:0.5" "159:201:1:0.75:0.5" "160:217:1:0.75:0.5" "159:233:1:0.75:0.5" "159:249:1:0.75:0.5" "160:264:1:0.75:0.5" "143:269:1:0.5:0.5" "191:233:0.6:0.6:0.6" "190:217:0.6:0.6:0.6" "190:198:0.6:0.6:0.6" "326:197:0.6:0.6:0.6" "327:215:0.6:0.6:0.6" "327:233:0.6:0.6:0.6" "306:169:1:1:0.5" "307:152:1:1:0.5" "309:136:1:1:0.5" "310:120:1:1:0.5" "309:104:1:1:0.5" "33:172:1:0.5:0.5" "155:285:1:0.5:0.5" "401:290:0.5:0.5:1" "424:340:0.5:0.5:1" "134:232:1:0.5:0.5" "131:340:1:0.5:0.5" "270:133:.75:1:.5" "229:172:.75:1:.5" "230:156:0.75:1:0.5" "231:141:0.75:1:0.5" "230:125:0.75:1:0.5" "230:109:0.75:1:0.5" "213:174:.75:1:.5" "215:108:.75:1:.5" "204:137:1:1:.5" "335:155:0.6:0.6:0.6" "333:137:0.6:0.6:0.6" "332:121:0.6:0.6:0.6"  ;
	setAttr ".width" -type "Int32Array" 201 383 85 15 17 47 36
		 48 39 38 37 38 110 43 111 23 13 32 22
		 33 22 22 37 113 112 34 12 37 37 38 38
		 42 23 21 25 26 63 25 19 26 24 16 27
		 16 27 138 232 91 87 32 18 54 192 44 190
		 24 25 24 25 29 27 66 66 87 57 12 12
		 12 12 12 12 12 12 12 12 12 12 12 12
		 12 12 12 12 12 12 12 12 12 12 12 12
		 12 12 12 12 12 12 12 12 12 12 12 12
		 55 56 54 51 53 52 143 130 12 12 12 12
		 12 12 12 12 12 12 12 12 12 21 21 21
		 12 12 12 12 12 12 12 12 12 12 12 12
		 12 12 21 21 21 12 12 12 12 12 12 12
		 12 12 12 12 12 12 12 21 12 12 12 12
		 12 12 12 12 12 12 12 12 12 12 53 52
		 53 54 54 55 18 18 16 16 17 12 21 21
		 21 21 21 31 12 12 12 12 12 12 12 21
		 52 53 55 ;
	setAttr ".height" -type "Int32Array" 201 16 13 13 11 20 13
		 35 12 13 12 12 12 16 29 23 15 30 22
		 31 21 22 30 31 11 30 14 13 13 15 12
		 16 26 21 25 11 13 25 22 24 12 16 24
		 16 26 11 13 18 45 22 14 17 13 21 15
		 25 22 25 22 11 13 16 16 49 20 13 13
		 13 13 13 13 13 13 13 13 13 13 13 13
		 13 13 13 13 13 13 13 13 13 13 13 13
		 13 13 13 13 13 13 13 13 13 13 13 13
		 13 14 15 13 13 15 18 18 13 13 13 13
		 13 13 13 13 13 13 13 13 13 15 15 15
		 13 13 13 13 13 13 13 13 13 13 13 13
		 13 13 15 15 15 13 13 13 13 13 13 13
		 13 13 13 13 13 13 13 15 13 13 13 13
		 13 13 13 13 13 13 13 13 13 13 15 12
		 14 13 14 13 11 13 13 12 12 13 15 15
		 15 15 15 17 13 13 13 13 13 13 13 15
		 15 13 13 ;
	setAttr ".overlay" -type "stringArray" 201 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".command" -type "stringArray" 201 "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_body(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" c_root_anim\"" "abxPickerSelect \" c_spine_2_anim\"" "abxPickerSelect \" c_spine_3_anim\"" "abxPickerSelect \" r_clavicle_anim\"" "abxPickerSelect \" c_neck_anim_set\"" "abxPickerSelect \" c_head_anim\"" "abxPickerSelect \" l_fingerIndex_3_anim l_fingerIndex_2_anim l_fingerIndex_1_anim l_metacarpalIndex_1_anim\"" "abxPickerSelect \" l_fingerMiddle_3_anim l_fingerMiddle_2_anim l_fingerMiddle_1_anim l_metacarpalMiddle_1_anim\"" "abxPickerSelect \" l_fingerRing_3_anim l_fingerRing_2_anim l_fingerRing_1_anim l_metacarpalRing_1_anim\"" "abxPickerSelect \" l_fingerLittle_3_anim l_fingerLittle_2_anim l_fingerLittle_1_anim l_metacarpalLittle_1_anim\"" "abxPickerSelect \" l_finger_anim_set\"" "abxPickerSelect \" l_fingerThumb_3_anim l_fingerThumb_2_anim l_fingerThumb_1_anim\"" "abxPickerSelect \" l_hand_global_anim_set\"" "abxPickerSelect \" l_arm_1_fk_anim\"" "abxPickerSelect \" l_arm_ik_pv_anim\"" "abxPickerSelect \" l_hand_ik_anim\"" "abxPickerSelect \" l_arm_2_fk_anim\"" "abxPickerSelect \" l_hand_fk_anim\"" "abxPickerSelect \" r_arm_1_fk_anim\"" "abxPickerSelect \" r_arm_2_fk_anim\"" "abxPickerSelect \" r_hand_fk_anim\"" "abxPickerSelect \" r_hand_global_anim_set\"" "abxPickerSelect \" r_finger_anim_set\"" "abxPickerSelect \" r_hand_ik_anim\"" "abxPickerSelect \" r_arm_ik_pv_anim\"" "abxPickerSelect \" r_fingerLittle_3_anim r_fingerLittle_2_anim r_fingerLittle_1_anim r_metacarpalLittle_1_anim\"" "abxPickerSelect \" r_fingerRing_3_anim r_fingerRing_2_anim r_fingerRing_1_anim r_metacarpalRing_1_anim\"" "abxPickerSelect \" r_fingerMiddle_3_anim r_fingerMiddle_2_anim r_fingerMiddle_1_anim r_metacarpalMiddle_1_anim\"" "abxPickerSelect \" r_fingerIndex_3_anim r_fingerIndex_2_anim r_fingerIndex_1_anim r_metacarpalIndex_1_anim\"" "abxPickerSelect \" r_fingerThumb_3_anim r_fingerThumb_2_anim r_fingerThumb_1_anim\"" "abxPickerSelect \" r_leg_1_fk_anim\"" "abxPickerSelect \" r_leg_2_fk_anim\"" "abxPickerSelect \" r_foot_fk_anim\"" "abxPickerSelect \" r_toes_fk_anim\"" "abxPickerSelect \" c_pelvis_anim\"" "abxPickerSelect \" l_leg_1_fk_anim\"" "abxPickerSelect \" l_leg_2_fk_anim\"" "abxPickerSelect \" l_foot_fk_anim\"" "abxPickerSelect \" l_toes_fk_anim\"" "abxPickerSelect \" l_leg_ik_pv_anim\"" "abxPickerSelect \" l_foot_ik_anim\"" "abxPickerSelect \" r_leg_ik_pv_anim\"" "abxPickerSelect \" r_foot_ik_anim\"" "abxPickerSelect \" c_traj_anim\"" "abxPickerSelect \" c_position_anim\"" "abxPickerSelect \" head_global_anim_set\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_additionnal(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \" c_fly_anim\"" "abxPickerSelect \" c_spine_1_anim\"" "abxPickerSelect \" c_shoulders_anim\"" "abxPickerSelect \" r_arm_global_anim_set\"" "abxPickerSelect \" l_clavicle_anim\"" "abxPickerSelect \" l_arm_global_anim_set\"" "abxPickerSelect \" r_arm_switch_anim\"" "abxPickerSelect \" l_arm_switch_anim\"" "abxPickerSelect \" r_leg_switch_anim\"" "abxPickerSelect \" l_leg_switch_anim\"" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_r_leg_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_l_leg_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_l_arm_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.switch_r_arm_kinematics(\\\"\"+$pickrPrefix+\"\\\")\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.reset_selected()\")" "global string $pickrPrefix;\npython(\"from smks_core.rigging import abx_picker\");\npython(\"abx_picker.select_remains(\\\"\"+$pickrPrefix+\"\\\")\")" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \"\"" "abxPickerSelect \" r_arm_ribbon1_1_anim\"" "abxPickerSelect \"\"" "abxPickerSelect \" r_fingerRing_3_anim\"" "abxPickerSelect \" r_fingerRing_2_anim\"" "abxPickerSelect \" r_fingerRing_1_anim\"" "abxPickerSelect \" r_metacarpalRing_1_anim\"" "abxPickerSelect \" r_fingerMiddle_3_anim\"" "abxPickerSelect \" r_fingerMiddle_2_anim\"" "abxPickerSelect \" r_fingerMiddle_1_anim\"" "abxPickerSelect \" r_metacarpalMiddle_1_anim\"" "abxPickerSelect \" r_fingerIndex_3_anim\"" "abxPickerSelect \" r_fingerIndex_2_anim\"" "abxPickerSelect \" r_fingerIndex_1_anim\"" "abxPickerSelect \" r_metacarpalIndex_1_anim\"" "abxPickerSelect \" r_fingerThumb_3_anim\"" "abxPickerSelect \" r_fingerThumb_2_anim\"" "abxPickerSelect \" r_fingerThumb_1_anim\"" "abxPickerSelect \"\"" "abxPickerToggle \" r_arm_switch_anim\" \" MiddleDisplay\"" "abxPickerToggle \" r_arm_switch_anim\" \" ExtremesDisplay\"" "abxPickerToggle \" r_arm_switch_anim\" \" SubAnimsDisplay\"" "abxPickerToggle \" l_arm_switch_anim\" \" MiddleDisplay\"" "abxPickerToggle \" l_arm_switch_anim\" \" ExtremesDisplay\"" "abxPickerToggle \" l_arm_switch_anim\" \" SubAnimsDisplay\"" "abxPickerSelect \" r_leg_global_anim_set\"" "abxPickerSelect \" l_leg_global_anim_set\"" "abxPickerSelect \" r_arm_ribbon1_2_anim\"" "abxPickerSelect \" r_arm_ribbon1_3_anim\"" "abxPickerSelect \" r_arm_ribbon1_4_anim\"" "abxPickerSelect \" r_arm_ribbon1_5_anim\"" "abxPickerSelect \" r_arm_ribbon2_5_anim\"" "abxPickerSelect \" r_arm_ribbon2_4_anim\"" "abxPickerSelect \" r_arm_ribbon2_3_anim\"" "abxPickerSelect \" r_arm_ribbon2_2_anim\"" "abxPickerSelect \" r_arm_ribbon2_1_anim\"" "abxPickerSelect \" r_arm_ribbon1_first_anim\"" "abxPickerSelect \" r_arm_ribbon1_last_anim\"" "abxPickerSelect \" r_arm_ribbon2_first_anim\"" "abxPickerSelect \" r_arm_ribbon2_last_anim\"" "abxPickerSelect \" r_arm_ribbon2_mid_anim\"" "abxPickerSelect \" r_arm_ribbon1_mid_anim\"" "abxPickerSelect \" r_arm_mid0_anim\"" "abxPickerSelect \" l_arm_ribbon1_5_anim\"" "abxPickerSelect \" l_arm_ribbon1_4_anim\"" "abxPickerSelect \" l_arm_ribbon1_3_anim\"" "abxPickerSelect \" l_arm_ribbon1_2_anim\"" "abxPickerSelect \" l_arm_ribbon1_1_anim\"" "abxPickerSelect \" l_arm_ribbon2_5_anim\"" "abxPickerSelect \" l_arm_ribbon2_4_anim\"" "abxPickerSelect \" l_arm_ribbon2_3_anim\"" "abxPickerSelect \" l_arm_ribbon2_2_anim\"" "abxPickerSelect \" l_arm_ribbon2_1_anim\"" "abxPickerSelect \" l_arm_ribbon2_first_anim\"" "abxPickerSelect \" l_arm_ribbon2_last_anim\"" "abxPickerSelect \" l_arm_ribbon1_last_anim\"" "abxPickerSelect \" l_arm_ribbon1_first_anim\"" "abxPickerSelect \" l_arm_mid0_anim\"" "abxPickerSelect \" l_arm_ribbon1_mid_anim\"" "abxPickerSelect \" l_arm_ribbon2_mid_anim\"" "abxPickerSelect \" l_leg_ribbon1_2_anim\"" "abxPickerSelect \" l_leg_ribbon1_2_anim\"" "abxPickerSelect \" l_leg_ribbon1_2_anim\"" "abxPickerSelect \" l_leg_ribbon1_2_anim\"" "abxPickerSelect \" l_leg_ribbon1_2_anim\"" "abxPickerSelect \" l_leg_ribbon2_5_anim\"" "abxPickerSelect \" l_leg_ribbon2_4_anim\"" "abxPickerSelect \" l_leg_ribbon2_3_anim\"" "abxPickerSelect \" l_leg_ribbon2_2_anim\"" "abxPickerSelect \" l_leg_ribbon2_1_anim\"" "abxPickerSelect \" l_leg_ribbon2_last_anim\"" "abxPickerSelect \" l_leg_ribbon2_first_anim\"" "abxPickerSelect \" l_leg_ribbon1_first_anim\"" "abxPickerSelect \" l_leg_ribbon1_last_anim\"" "abxPickerSelect \" l_leg_ribbon1_mid_anim\"" "abxPickerSelect \" r_leg_ribbon2_1_anim\"" "abxPickerSelect \" r_leg_ribbon2_2_anim\"" "abxPickerSelect \" r_leg_ribbon2_3_anim\"" "abxPickerSelect \" r_leg_ribbon2_4_anim\"" "abxPickerSelect \" r_leg_ribbon2_5_anim\"" "abxPickerSelect \" r_leg_ribbon2_last_anim\"" "abxPickerSelect \" r_leg_ribbon2_first_anim\"" "abxPickerSelect \" r_leg_ribbon1_first_anim\"" "abxPickerSelect \" r_leg_ribbon1_5_anim\"" "abxPickerSelect \" r_leg_ribbon1_4_anim\"" "abxPickerSelect \" r_leg_ribbon1_3_anim\"" "abxPickerSelect \" r_leg_ribbon1_2_anim\"" "abxPickerSelect \" r_leg_ribbon1_1_anim\"" "abxPickerSelect \" r_leg_ribbon1_last_anim\"" "abxPickerToggle \" r_leg_switch_anim\" \" SubAnimsDisplay\"" "abxPickerToggle \" r_leg_switch_anim\" \" ExtremesDisplay\"" "abxPickerToggle \" r_leg_switch_anim\" \" MiddleDisplay\"" "abxPickerToggle \" l_leg_switch_anim\" \" MiddleDisplay\"" "abxPickerToggle \" l_leg_switch_anim\" \" ExtremesDisplay\"" "abxPickerToggle \" l_leg_switch_anim\" \" SubAnimsDisplay\"" "abxPickerSelect \" c_spineFK_1_anim\"" "abxPickerSelect \" c_spineFK_2_anim\"" "abxPickerSelect \" c_spineFK_3_anim\"" "abxPickerSelect \" c_spineFK_4_anim\"" "abxPickerSelect \" c_spineFK_5_anim\"" "abxPickerSelect \" c_spine_2_anim\"" "abxPickerSelect \" r_leg_mid0_anim\"" "abxPickerSelect \" l_leg_mid0_anim\"" "abxPickerSelect \" l_leg_ribbon2_mid_anim\"" "abxPickerSelect \" r_leg_ribbon1_mid_anim\"" "abxPickerSelect \" r_leg_ribbon2_mid_anim\"" "abxPickerToggle \" c_root_anim\" \" spine_ribbon\"" "abxPickerSelect \" c_spine_ribbon1_5_anim\"" "abxPickerSelect \" c_spine_ribbon1_4_anim\"" "abxPickerSelect \" c_spine_ribbon1_3_anim\"" "abxPickerSelect \" c_spine_ribbon1_2_anim\"" "abxPickerSelect \" c_spine_ribbon1_1_anim\"" "abxPickerSelect \" c_spine_ribbon1_first_anim\"" "abxPickerSelect \" c_spine_ribbon1_last_anim\"" "abxPickerSelect \" c_spine_ribbon1_mid_anim\"" "abxPickerToggle \" c_spine_1_anim\" \" SubAnimsDisplay\"" "abxPickerToggle \" c_spine_1_anim\" \" ExtremesDisplay\"" "abxPickerToggle \" c_spine_1_anim\" \" MiddleDisplay\""  ;
	setAttr ".image" -type "stringArray" 201 "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" ""  ;
	setAttr ".label" -type "stringArray" 201 "All Body" "Root" "IK" "IK" "Clavicle" "Neck" "Head" "Index" "Middle" "Ring" "Little" "Fingers All" "Thumb" "Hand All" "FK" "Pv" "IK" "FK" "FK" "FK" "FK" "FK" "Hand All" "Fingers All" "IK" "Pv" "Little" "Ring" "Middle" "Index" "Thumb" "FK" "FK" "FK" "toes" "Pelvis" "FK" "FK" "FK" "toes" "Pv" "IK" "Pv" "IK" "Traj" "Position" "Head All" "Additionnal" "Fly" "IK" "Shoulders" "Arm All" "Clavicle" "Arm All" "Sw" "Sw" "Sw" "Sw" "IK/FK" "IK/FK" "Switch IK/FK" "Switch IK/FK" "Reset Attributes" "Remains" "m" "1" "2" "3" "m" "1" "2" "3" "m" "1" "2" "3" "m" "1" "2" "3" "2" "3" "3" "2" "1" "m" "3" "2" "1" "m" "3" "2" "1" "m" "3" "2" "1" "m" "3" "2" "1" "1" "Middle" "Extremes" "SubAnims" "Middle" "Extremes" "SubAnims" "Leg All" "Leg All" "2" "3" "4" "5" "5" "4" "3" "2" "1" "f" "l" "f" "l" "mid" "mid" "mid" "5" "4" "3" "2" "1" "5" "4" "3" "2" "1" "f" "l" "l" "f" "mid" "mid" "mid" "5" "4" "3" "2" "1" "5" "4" "3" "2" "1" "l" "f" "f" "l" "mid" "1" "2" "3" "4" "5" "l" "f" "f" "5" "4" "3" "2" "1" "l" "SubAnims" "Extremes" "Middle" "Middle" "Extremes" "SubAnims" "FK" "FK" "FK" "FK" "FK" "1" "mid" "mid" "mid" "mid" "mid" "IK/FK" "5" "4" "3" "2" "1" "f" "l" "mid" "SubAnims" "Extremes" "Middle"  ;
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
	setAttr -s 34 ".st";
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
	setAttr -s 59 ".dsm";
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
dataStructure -fmt "raw" -as "name=mapManager_grass_c_geo:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchD_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_baseScatter:string=value";
dataStructure -fmt "raw" -as "name=notes_groundC_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_grass_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=TifLocation:string=Path";
dataStructure -fmt "raw" -as "name=mapManager_trees_left1:string=value";
dataStructure -fmt "raw" -as "name=notes_suelo:string=value";
dataStructure -fmt "raw" -as "name=notes_mountains_parShape:string=value";
dataStructure -fmt "raw" -as "name=Curvature:float=mean:float=gaussian:float=ABS:float=RMS";
dataStructure -fmt "raw" -as "name=mapManager_degraded:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane1:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchF_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_right_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_snapshot_floor:string=value";
dataStructure -fmt "raw" -as "name=externalContentTablZ:string=nodZ:string=key:string=upath:uint32=upathcrc:string=rpath:string=roles";
dataStructure -fmt "raw" -as "name=notes_groundD_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_snapshot_floor:string=value";
dataStructure -fmt "raw" -as "name=notes_slopes_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane3:string=value";
dataStructure -fmt "raw" -as "name=notes_decayLeaves_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_baseScatt:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane2:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchE_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_widlPatchB_parShape:string=value";
dataStructure -fmt "raw" -as "name=DiffArea:float=value";
dataStructure -fmt "raw" -as "name=mapManager_ground:string=value";
dataStructure -fmt "raw" -as "name=idStructure:int32=ID";
dataStructure -fmt "raw" -as "name=Offset:float[3]=value";
dataStructure -fmt "raw" -as "name=mapManager_juneBackYard:string=value";
dataStructure -fmt "raw" -as "name=notes_groundA_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane4:string=value";
dataStructure -fmt "raw" -as "name=notes_ground_c_geo:string=value";
dataStructure -fmt "raw" -as "name=mapManager_snapshot_CombinedGrass:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchA_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_baseLeaves:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassA_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchB_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_bushes_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchA_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_base_hojas:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesMountainsGrass_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane2:string=value";
dataStructure -fmt "raw" -as "name=mapManager_grassBase:string=value";
dataStructure -fmt "raw" -as "name=mapManager_suelo:string=value";
dataStructure -fmt "raw" -as "name=notes_snapshot_CombinedGrass:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassD_Combined:string=value";
dataStructure -fmt "raw" -as "name=mapManager_floorOrangeConcrete_c_geo:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchC_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassB_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_trees_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_snapshot_Combined:string=value";
dataStructure -fmt "raw" -as "name=mapManager_polySurface56:string=value";
dataStructure -fmt "raw" -as "name=mapManager_baseScatter:string=value";
dataStructure -fmt "raw" -as "name=notes_groundB_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_base_hojas:string=value";
dataStructure -fmt "raw" -as "name=Blur3dMetaData:string=Blur3dValue";
dataStructure -fmt "raw" -as "name=notes_wildPatchG_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_polySurface56:string=value";
dataStructure -fmt "raw" -as "name=mapManager_ground_c_geo:string=value";
dataStructure -fmt "raw" -as "name=mapManager_baseScatt:string=value";
dataStructure -fmt "raw" -as "name=notes_juneBackYard:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchC_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_grassBase:string=value";
dataStructure -fmt "raw" -as "name=notes_ground:string=value";
dataStructure -fmt "raw" -as "name=notes_degraded:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane4:string=value";
dataStructure -fmt "raw" -as "name=notes_grass_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=notes_snapshot_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_decayLeavesCarousel_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassesCenter_parShape:string=value";
dataStructure -fmt "raw" -as "name=DiffEdge:float=value";
dataStructure -fmt "raw" -as "name=notes_base_right:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassC_Combined:string=value";
dataStructure -fmt "raw" -as "name=OffStruct:float=Offset";
dataStructure -fmt "raw" -as "name=notes_wildPatchDegraded_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassD_Combined:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesMountainsGrass_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_grass_c_geo:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane3:string=value";
dataStructure -fmt "raw" -as "name=IdStruct:int32=ID";
dataStructure -fmt "raw" -as "name=mapManager_trees_left:string=value";
dataStructure -fmt "raw" -as "name=mapManager_slopesGroundGrassA_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane6:string=value";
dataStructure -fmt "raw" -as "name=notes_groundWoods_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=notes_ferns_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_base_right:string=value";
dataStructure -fmt "raw" -as "name=OrgStruct:float[3]=Origin Point";
dataStructure -fmt "raw" -as "name=mapManager_pPlane6:string=value";
dataStructure -fmt "raw" -as "name=notes_base_left:string=value";
dataStructure -fmt "raw" -as "name=notes_decayGrassPatchD_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_wildPatchH_parShape:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassB_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_pPlane5:string=value";
dataStructure -fmt "raw" -as "name=notes_slopesGroundGrassC_Combined:string=value";
dataStructure -fmt "raw" -as "name=notes_trees_left1:string=value";
dataStructure -fmt "raw" -as "name=keyValueStructure:string=value";
dataStructure -fmt "raw" -as "name=mapManager_base_left:string=value";
dataStructure -fmt "raw" -as "name=notes_floorOrangeConcrete_c_geo:string=value";
dataStructure -fmt "raw" -as "name=notes_trees_left:string=value";
dataStructure -fmt "raw" -as "name=notes_baseLeaves:string=value";
dataStructure -fmt "raw" -as "name=notes_grassJuneBackYard_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_groundWoods_c_geo1:string=value";
dataStructure -fmt "raw" -as "name=notes_left_parShape:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane1:string=value";
dataStructure -fmt "raw" -as "name=mapManager_pPlane5:string=value";
// End of body_picker_quickos.ma
