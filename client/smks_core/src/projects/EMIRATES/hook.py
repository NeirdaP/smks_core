"""EMIRATES HOOK SCRIPT Module."""
import sys

from maya import cmds

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.core.nodes.naming.utils import remove_all_namespaces
from smks_core.src.pymel.core.nodes.selection import get_selected_meshes
from smks_core.src.maya.core.references_utils import import_references
from smks_core.src.pymel.core.actor_utils import actorize
from smks_core.src.maya.rigging.clean import delete_hidden_items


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
if cmds.objExists(model_grp):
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
    if cmds.objExists(item):
        logger.info('Parenting item {} to {}...'.format(item, model_grp))
        cmds.parent(item, model_grp)
        if item == 'Hat':
            cmds.scaleConstraint('skull_up_02', item, mo=1)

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
    elif cmds.objExists('position') or cmds.objExists('world_CTRL'):
        logger.info(
            "{}Asset '{}' already has a position controller and will be "
            "skipped.".format(SPACE, asset))
    else:
        transforms = cmds.ls(type='transform')
        cmds.select(transforms, replace=True)
        meshes = get_selected_meshes()
        actorize(meshes)

# Update BKSN -----------------------------------------------------------------
logger.info('Updating BKSN...')
if asset_type == 'SETS':
    # Create an empty BKSN
    logger.info('static bksn content: {}'.format(cmds.sets(bksn, q=True)))
else:
    pass


logger.info('Hook Done.')
