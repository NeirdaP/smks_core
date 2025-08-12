from . import get_asset_mod_locator
import debug_lib as dg
import maya.cmds as cmds

def connect_mod_vis():
	
	debug = 0

	### Connecting Mod Visibility Attribute ###
	
	LOGGER.info(1, debug, 'Connecting Mod Visibility Attribute...')

	error_message = ''

	walk_ctrl = 'walk_ctrl'
	if not cmds.objExists(walk_ctrl):
		error_message += "\nError: walk_ctrl ("+walk_ctrl+") doesn't exist"
	
	mod_vis_attribute = walk_ctrl+'.modVis'
	if not cmds.objExists(mod_vis_attribute):
		error_message += "\nError: mod_vis_attribute ("+mod_vis_attribute+") doesn't exist"

	asset_mod_locator = get_asset_mod_locator.get_asset_mod_locator()
	if not cmds.objExists(asset_mod_locator):
		error_message += "\nError: asset_mod_locator ("+asset_mod_locator+") doesn't exist"

	visibility_attribute = asset_mod_locator+".visibility"
	if not cmds.objExists(visibility_attribute):
		error_message += "\nError: visibility_attribute ("+visibility_attribute+") doesn't exist"

	if error_message != '':
		LOGGER.info(2, debug,  error_message)
		return None

	cmds.connectAttr( mod_vis_attribute, visibility_attribute);						# Connecting mod_vis_attribute into visibility_attribute
	cmds.setAttr(visibility_attribute, lock=True);									# Locking visibility_attribute

	LOGGER.info(1, debug, 'Mod Visibility Attribute Connected.')
