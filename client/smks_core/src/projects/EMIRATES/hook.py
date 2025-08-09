"""EMIRATES HOOK SCRIPT Module."""
import sys
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
import maya.cmds

from smks_core.src.maya.nodes.naming.utils import remove_all_namespaces
from smks_core.src.maya.references.cmds import import_references
from smks_core.src.maya.rigging.actor import actorize

from smks_core.src.maya.rigging.clean import delete_hidden_items
from smks_core.src.maya.pymel_scene import get_selected_meshes

# Logger ----------------------------------------------------------------------
logger = LOGGER.getLogger('hook')
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

# Import References -----------------------------------------------------------
logger.info('Importing references...')
import_references()

# Remove Namespaces -----------------------------------------------------------
logger.info('Removing all Namespaces...')
remove_all_namespaces()

model_grp = 'MODEL__grp'
# Remove hidden meshes
if maya.cmds.objExists(model_grp):
    delete_hidden_items(
        [model_grp, ], children=True, object_type='mesh')

items = (
    'hatAcademia',
    'group_casquette',
    'Hat',
    'casquette',
    'chinion',
)
for item in items:
    if maya.cmds.objExists(item):
        logger.info('Parenting item {} to {}...'.format(item, model_grp))
        maya.cmds.parent(item, model_grp)
        if item == 'Hat':
            maya.cmds.scaleConstraint('skull_up_02', item, mo=1)

# Actorize when necessary -----------------------------------------------------
asset = get_scene_info('asset')
logger.info("Asset: '{}'".format(asset))

asset_type = get_scene_info('asset_type')
logger.info("{}type: '{}'".format(SPACE, asset_type))

if asset_type in ('PROPS',):
    exception_assets = (
        'Briefcase',
        'Banner',
        'Micro',
    )
    if asset in exception_assets:
        logger.info(
            "{}Asset '{}' is an exception and will be skipped."
            .format(SPACE, asset))
    elif maya.cmds.objExists('position') or maya.cmds.objExists('world_CTRL'):
        logger.info(
            "{}Asset '{}' already has a position controller and will be "
            "skipped.".format(SPACE, asset))
    else:
        transforms = maya.cmds.ls(type='transform')
        maya.cmds.select(transforms, replace=True)
        meshes = get_selected_meshes()
        actorize(meshes)

# Update BKSN -----------------------------------------------------------------
logger.info('Updating BKSN...')
if asset_type == 'SETS':
    # Create an empty BKSN
    # bksn = tools.add_type_to_static_bksn(item_type='mesh')
    logger.info('static bksn content: {}'.format(maya.cmds.sets(bksn, q=True)))
else:
    pass
    # bksn = tools.add_type_to_BKSN(item_type='mesh')
# logger.info('bksn: {}'.format(bksn))

# logger.info('set_members: {}'.format(maya.cmds.sets(bksn, q=True)))
# logger.info('select: {}'.format(maya.cmds.select(bksn)))

# model_grp_name = 'MODEL__grp'
# tools.add_to_BKSN(name_pattern=model_grp_name)

logger.info('Hook Done.')
