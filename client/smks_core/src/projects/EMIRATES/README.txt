# ---- Anim Picker ----
import anim_picker
anim_picker.load()



# Reset selected controls (also works on sets of controls)
import resetAttr as ra
ra.reset_attr()



# Match IK/FK (toggle)
# Select any control from an arm or a leg
import matchIkfk as ikfk
ikfk.match_ikfk(inview_message=1)



# Pin IK (no toggle)
# Select any control from an arm or a leg
import matchIkfk as ikfk
ikfk.match_ikfk(do_pin=1,inview_message=1)
