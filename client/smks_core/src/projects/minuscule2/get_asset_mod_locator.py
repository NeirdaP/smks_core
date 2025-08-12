from . import get_asset_name
import debug_lib as dg

def get_asset_mod_locator():

	debug = 0
	
	asset_name = get_asset_name.get_asset_name()
	LOGGER.info(1, debug, 'asset_name: %s ' % asset_name)
	locator_name = 'C_'+asset_name+'_loc'
	LOGGER.info(1, debug, 'locator_name: %s' % locator_name)
	return locator_name
