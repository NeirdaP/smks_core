# PICKER MEL COMMANDS ---------------------------------------------------------

# All Anim command (includes Facial)
# select -r "*_anim" "facial:*_anim"; string $sel[] = `ls -sl`; headsUpMessage -time 2 ("Selected " + `size $sel` + " controllers");

# All Facial command
# select -r "facial:*_anim"; string $sel[] = `ls -sl`; headsUpMessage -time 2 ("Selected " + `size $sel` + " controllers");

# Additionnal command
# select -r "*_anim"; select -d "all_anim_set"; string $sel[] = `ls -sl`; headsUpMessage -time 2 ("Selected " + `size $sel` + " controllers");
# -----------------------------------------------------------------------------

# PICKER IMPORT COMMANDS ------------------------------------------------------
#file -import -type "mayaAscii"  -ignoreVersion -mergeNamespacesOnClash false -rpr "new" -options "v=0;"  -pr  -importTimeRange "combine" "L:/RIGBANK/automonk/abx_picker/body_picker.ma";
#file -import -type "mayaAscii"  -ignoreVersion -mergeNamespacesOnClash false -rpr "new" -options "v=0;"  -pr  -importTimeRange "combine" "L:/RIGBANK/automonk/abx_picker/face_picker.ma";
# -----------------------------------------------------------------------------
