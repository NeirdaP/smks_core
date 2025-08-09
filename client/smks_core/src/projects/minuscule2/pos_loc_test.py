def pos_loc_test():
	import maya.cmds as cmds
	import toolPrint
	from . import get_asset_name

	### Test if POS_'asset_name'_LOC exists in the scene ###
	asset_name = get_asset_name.get_asset_name()

	upper_asset_name = asset_name.upper() 

	pos_loc_name = 'POS_'+upper_asset_name+'_LOC'

	print("\n"+toolPrint.toolPrint("POS_LOC_TEST")+"Looking for \'"+pos_loc_name+"\' locator...")
	
	if cmds.objExists(pos_loc_name):
		print(toolPrint.toolPrint('POS_LOC_TEST')+"pos_loc_name '"+pos_loc_name+"' exists.")
		return pos_loc_name
	else:
		print(toolPrint.toolPrint('POS_LOC_TEST')+"pos_loc_name '"+pos_loc_name+"' doesn't exist.")
		return None