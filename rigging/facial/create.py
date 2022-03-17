import pprint
import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import create
from smks_core.utils.maya import decorators

"""
Dans l'idee jimagine qu'on peut prevoir:
- un set de joints et de controleurs pour la partie skinning du rig facial
- un set de controleurs (avec cancel_null) pour les blendshapes
    - l_browIn
    - l_browMid
    - l_browOut
    - r_browIn
    - r_browMid
    - r_browOut
    - l_lidHigh
    - r_lidHigh
    - l_lidLow
    - r_lidLow
    - l_nostril
    - r_nostril
    - mouth
    - jaw
    - jaw_retain
- un node bcs avec les shapes obligatoires:
    - brow_up_down (-10:10)
    - bowIn_up_down (-10:10)
    - browMid_up_down (-10:10)
    - browOut_up_down (-10:10)
    - lidHigh_up_down (-10:10)
    - lidLow_up_down (-10:10)
    - mouth_up_down (-10:10)
    - mouth_left_right (-10:10)
    - c_lipHigh_up_down (-10:10)
    - c_lipLow_up_down (-10:10)
    - l_lipHigh_up_down (-10:10)
    - l_lipLow_up_down (-10:10)
    - r_lipHigh_up_down (-10:10)
    - r_lipLow_up_down (-10:10)
    - corner_in_out (-10:10)
    - corner_up_down (-10:10)
    - jaw_up_down (-10:10)
    - jaw_left_right (-10:10)
"""


FACIAL_PARTS = (
    'nose',
    'mouth',
    'lipHigh',
    'lipLow',
    'jaw',
)
FACIAL_SIDED_PARTS = (
    'eyebrow',
    'eyebrowIn',
    'eyebrowMid',
    'eyebrowOut',
    'eye',
    'cheekbone',
    'lipHigh',
    'corner',
)

DEFAULT_FACIAL_DIRECTION = (0, 0, 1)


def create_facial_set(
        controllers, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    """
    facial_anim_set_name = naming_convention.get_name('anim', 'set')
    facial_anim_set = pm.sets(controllers, n=facial_anim_set_name)
    return facial_anim_set


@decorators.undoable
def create_items(
        core_name, side=None, naming_convention=DEFAULT_NAMING_CONVENTION):
    rig_node_types = ('locator', 'joint', 'controller')

    nodes = {}
    for rig_node_type in rig_node_types:
        new_node = create.rig_node(
            rig_node_type=rig_node_type,
            core_name=core_name,
            # matrix=list(IDENTITY),
            naming_convention=naming_convention,
            # parent=None,
            # ref_transform=None,
            side=side,
            # scale=DEFAULT_SCALE,
        )
        LOGGER.info('new_node: {}'.format(new_node))
        key = '{}s'.format(rig_node_type)
        nodes[key] = new_node

    pprint.pprint(nodes)


def create_base_rig(
        naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    """
    Create a group of facial controllers based on given naming_convention
    """
    ind = Indent(indent)

    LOGGER.info('{}Creating base rig items...'.format(ind.nt()))
    for core_name in FACIAL_PARTS:
        LOGGER.info('{}- {}'.format(ind.nt(1), core_name))
        create_items(core_name)

    for core_name in FACIAL_SIDED_PARTS:
        for side in ('left', 'right'):
            create_items(core_name, side=side)
