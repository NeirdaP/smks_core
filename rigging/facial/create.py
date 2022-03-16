import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import create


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


def create_node(item_type, name="facial_node#", side=None):
    if item_type == 'joint':
        result = create.create_node(
            core_name=name,
            node_type=item_type,
            side=side)
    elif item_type == 'controller':
        result = create.create_controller(
            name=name,
            shape_preset='SenzuBean',
            shape_direction=DEFAULT_FACIAL_DIRECTION,
        )
    else:
        raise TypeError('Unrecognized item type \"{}\"'.format(item_type))

    LOGGER.info('result: {}'.format(result))


def create_items(
        core_name, side=None, naming_convention=DEFAULT_NAMING_CONVENTION):
    item_types = ('locator', 'joint', 'controller')

    for item_type in item_types:
        name = naming_convention.get_name(
            core_name, item_type, side=side)
        create_node(item_type, name=name)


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
