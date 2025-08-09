import maya.cmds
from smks_core.src.logging.singletons import LOGGER
from . import get_asset_mod_locator


def get_shapes_from_asset_loc():
    '''
    get a list of the shapes
    '''
    logger = LOGGER.getLogger(':')

    logger.info("Looking for asset_loc...")
    asset_loc = get_asset_mod_locator.get_asset_mod_locator()

    if asset_loc:
        logger.info("asset_loc: {}".format(asset_loc))

        # get all scene shapes
        shapes = maya.cmds.ls(type='mesh', noIntermediate=True, long=True)

        valid_shapes = []
        for shape in shapes:
            logger.info("shape: {}".format(shape))
            shape_short_name = shape.rsplit('|', 1)[-1]
            logger.info("shape_short_name: {}".format(shape_short_name))

            parent = shape.rsplit('|')[1]
            logger.info(
                "Checking if parent: '{}' is asset_loc: '{}'..."
                .format(parent, asset_loc))
            if parent == asset_loc:
                # add shape to valid_shapes
                valid_shapes.append(shape)

        return valid_shapes
