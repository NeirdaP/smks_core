import pprint
import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.indent import Indent
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.rigging.model_loc.create import create_new_model_loc

# from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
#
# from smks_core.src.maya import create_rig_node

# from smks_core.rigging.facial.parts import HeadRoot
# from smks_core.rigging.facial.parts import Brow, BrowIn, BrowMid, BrowOut
# from smks_core.rigging.facial.parts import LidHigh, LidLow
# from smks_core.rigging.facial.parts import Nostril
# from smks_core.rigging.facial.parts import Jaw
# from smks_core.rigging.facial.parts import Cheekbone
# from smks_core.rigging.facial.parts import Cheek
# from smks_core.rigging.facial.parts import LipHigh, LipLow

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


Retirer:
    Nose upDown OK
    Eye UpDown OK
    Cheekbone Down (inutile) OK

Ajouter:
    Snear (up only)
    jawRetain (upDown leftRight)

    Optionnal Eyelids
"""

UP = 'up'
UPDOWN = 'upDown'
INOUT = 'inOut'
LEFTRIGHT = 'leftRight'

UP_PATTERN = [UP, ]
UPDOWN_PATTERN = [UPDOWN, ]
CENTER_PATTERN = [UPDOWN, LEFTRIGHT]
SIDE_PATTERN = [UPDOWN, INOUT]
BROW_IN_PATTERN = [UPDOWN, 'in']
NOSTRIL_PATTERN = [UP, INOUT]
INOUT_PATTERN = [INOUT, ]

FACIAL_PARTS = {
    'mouth': CENTER_PATTERN,
    'lipHigh': UPDOWN_PATTERN,
    'lipLow': UPDOWN_PATTERN,
    'jaw': CENTER_PATTERN,
    'jawRetain': CENTER_PATTERN,
}
FACIAL_SIDED_PARTS = {
    'brow': UPDOWN_PATTERN,
    'browIn': BROW_IN_PATTERN,
    'browMid': UPDOWN_PATTERN,
    'browOut': UPDOWN_PATTERN,
    'lidHigh': UPDOWN_PATTERN,
    'lidLow': UPDOWN_PATTERN,
    'cheekbone': UP_PATTERN,
    'nostril': NOSTRIL_PATTERN,
    'cheek': INOUT_PATTERN,
    'lipHigh': UPDOWN_PATTERN,
    'lipLow': UPDOWN_PATTERN,
    'corner': SIDE_PATTERN,
}

DEFAULT_FACIAL_DIRECTION = (0, 0, 1)


HIERARCHY = (
    'headRoot',
    (
        ('brow', ()),
        ('browIn', ()),
        ('browMid', ()),
        ('browOut', ()),
        ('lidHigh', ()),
        ('lidLow', ()),
        ('cheekbone', ()),
        ('cheek', ()),
        ('nostril', ()),
        ('lipHigh', ()),
        ('lipLow', ()),
        ('jaw', ()),
    )
)
SIDED = {
    'headRoot': None,
    'brow': None,
    'browIn': None,
    'browMid': None,
    'browOut': None,
    'lidHigh': None,
    'lidLow': None,
    'cheekbone': None,
    'cheek': None,
    'nostril': None,
    'lipHigh': None,
    'lipLow': None,
    'jaw': None,
}


def model_locs(
        hierarchy_list, parent=None,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    for part, children in hierarchy_list:
        side = SIDED.get(part)
        LOGGER.info('side: {}'.format(side))
        part_name = naming_convention.get_name(
            core_name=part, side=side, item_type='model_loc')
        LOGGER.info('part_name: {}'.format(part_name))
        new_part = create_new_model_loc(part_name)
        if children:
            base_joints(children, parent=new_part)
    if parent is None:
        return new_part


# @decorators.undoable
# def base_joints(naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
#     """
#     Create a group of facial joints based on given naming_convention
#     """
#     ind = Indent(indent)

#     centered_joints = []
#     LOGGER.info('{}Creating base rig items...'.format(ind.nt()))
#     for core_name in FACIAL_PARTS:
#         LOGGER.info('{}- {}'.format(ind.nt(1), core_name))
#         centered_joints.append(joint(core_name))

#     sided_joints = []
#     for core_name in FACIAL_SIDED_PARTS:
#         for side in ('left', 'right'):
#             sided_joints.append(joint(core_name, side=side))


def create_facial_set(
        controllers, naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    """
    facial_anim_set_name = naming_convention.get_name('anim', 'set')
    facial_anim_set = pm.sets(controllers, n=facial_anim_set_name)
    return facial_anim_set


def create_rig_node(rig_node_type, core_name, naming_convention, parent, side):
    new_node = create_rig_node(
        rig_dag_type=rig_node_type,
        core_name=core_name,
        # matrix=list(IDENTITY),
        naming_convention=naming_convention,
        parent=parent,
        # ref_transform=None,
        side=side,
        # scale=DEFAULT_SCALE,
    )
    LOGGER.info('new_node: {}'.format(new_node))
    return new_node


def get_parent():
    last_rig_node_type = rig_node_types[i - 1]
    LOGGER.info('last_rig_node_type: {}'.format(last_rig_node_type))
    parent = nodes.get(last_rig_node_type, None)
    LOGGER.info('parent: {}'.format(parent))
    return parent


def create_items(
        core_name, side=None, naming_convention=DEFAULT_NAMING_CONVENTION):
    rig_node_types = ('locator', 'controller', 'joint')

    nodes = {}
    for i, rig_node_type in enumerate(rig_node_types):
        new_node = create_rig_node(
            rig_dag_type=rig_node_type,
            core_name=core_name,
            naming_convention=naming_convention,
            parent=get_parent(),
            side=side)
        nodes[rig_node_type] = new_node
    pprint.pprint(nodes)


@undoable
def base_rig(naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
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


def bs_duplicate(
        geometry, core_name, side=None,
        naming_convention=DEFAULT_NAMING_CONVENTION, parent=None):
    bs_name = naming_convention.get_name(core_name, 'blendShape', side=side)
    bs = pm.duplicate(geometry, rr=True, n=bs_name)[0]
    if parent:
        pm.parent(bs, parent)
    return bs


@undoable
def shape_network(
        geometry, naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    """
    Create a group of facial blendshapes based on given naming_convention
    """
    ind = Indent(indent)

    core_name = geometry.nodeName()

    bs_grp = create_rig_node(
        rig_dag_type='group',
        core_name=core_name,
        # matrix=list(IDENTITY),
        naming_convention=naming_convention,
        # parent=None,
        # ref_transform=None,
        # side=side,
        # scale=DEFAULT_SCALE,
    )
    LOGGER.info('bs_grp: {}'.format(bs_grp))

    LOGGER.info('{}Creating base rig items...'.format(ind.nt()))
    blendshapes = []
    for core_name, pattern in FACIAL_PARTS.items():
        for variation in pattern:
            variation_name = '{}_{}'.format(core_name, variation)
            LOGGER.info('{}- {}'.format(ind.nt(1), variation_name))
            blendshapes.append(bs_duplicate(
                geometry, variation_name, side='middle', parent=bs_grp))

    for core_name, pattern in FACIAL_SIDED_PARTS.items():
        for variation in pattern:
            variation_name = '{}_{}'.format(core_name, variation)
            LOGGER.info('{}- {}'.format(ind.nt(1), variation_name))
            blendshapes.append(bs_duplicate(
                geometry, variation_name, parent=bs_grp))

    # bcs_node = cmds.DPK_bcs(
    #     geometry, en=1, frontOfChain=True, sep=["%sL", "%sR"], fa="X",
    #     name='{}_bcsNode'.format(core_name))
    # LOGGER.info('bcsnode: {}'.format(bcs_node))

    # LOGGER.info('Selecting {} blendshapes...'.format(len(blendshapes)))
    # pm.select(blendshapes, r=True)

    # LOGGER.info('Selecting blendshapes to {}...'.format(bs_grp))
    # pm.parent(blendshapes, bs_grp)

    # LOGGER.info('Adding selected blendshapes to bcs node...')
    # cmds.DPK_bcsUI_call({"addObjs"})
