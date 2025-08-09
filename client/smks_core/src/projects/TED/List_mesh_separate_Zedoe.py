items = [
'Zedoe|Zedoe_Msh_Grp|msh_grp|armor_grp|armorSuspenders02_msh|armorSuspenders02_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|armor_grp|armorSuspenders_msh|armorSuspenders_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|arms_grp|arms_msh|arms_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|arms_grp|gloves_msh|gloves_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|arms_grp|glovesCube_msh|glovesCube_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|head_grp|hair_grp|glassesbase_msh|glassesbase_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|kneePad|kneepadAttach_msh|kneepadAttach_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|kneePad|kneepadFront_msh|kneepadFront_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|kneePad|kneepadMetal_msh|kneepadMetal_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoes_grp|shoes_metal|shoes_metalShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoes_grp|shoes_msh|shoes_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|armorArmsInt_msh|armorArmsInt_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|ArmsArmorsDown_msh|ArmsArmorsDown_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|ArmsArmorsUp_msh|ArmsArmorsUp_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|shirtStrap_msh|shirtStrap_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|shoulderstrapsCircle_msh|shoulderstrapsCircle_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|shoulderstrapsdown_msh|shoulderstrapsdown_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|shoulderstrapsInt_msh|shoulderstrapsInt_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|shoulderstrapsScrews_msh|shoulderstrapsScrews_mshShapeDeformed',
'Zedoe|Zedoe_Msh_Grp|msh_grp|shoulderstrap_grp|shoulderstrapsUp_msh|shoulderstrapsUp_mshShapeDeformed']

for item in items:
    name = 'mod:{}'.format(item.split('|')[-2])
    print(name)
    maya.cmds.select(name, add=True)