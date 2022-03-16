"""Create Module."""

import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya.lib import IDENTITY, TRANSFORM_TYPES, SHAPE_TYPES
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE, DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_DIRECTION, DEFAULT_SCALE


def create_node(
        core_name, node_type, side=None, parent=None,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    transform_types = {
        'group': 'transform',
        'joint': 'joint',
    }
    transform_type = transform_types.get(node_type)
    node_name = naming_convention.get_name(
        core_name=core_name, item_type=node_type, side=side)
    node = pm.createNode(transform_type, name=node_name, parent=parent)
    return node


# def create_group(name, children=[], parent=None):
#     """Create a group with the given name and optionnal children parented."""
#     new_group = create_transform(
#         transform_type=DEFAULT_TRANSFORM_TYPE, name=name, parent=parent)

#     valid_children = []
#     if children:
#         for child in children:
#             if not pm.objExists(child):
#                 LOGGER.warning(
#                     "Given child name '{}' does not exist".format(child))
#             else:
#                 if len(pm.ls(child)) > 1:
#                     LOGGER.warning(
#                         "More than one child named '{}' has been found, "
#                         "therefore Ignoring it.".format(child))
#                 else:
#                     valid_children.append(child)

#     if valid_children:
#         valid_children_length = len(valid_children)
#         children_length = len(children)
#         if valid_children_length < children_length:
#             LOGGER.warning(
#                 "Only {}/{} valid children have been found from given children"
#                 " list.".format(valid_children_length, children_length))
#         pm.parent(valid_children, new_group)
#     else:
#         LOGGER.warning(
#             'No valid children could be fround from given children list.')

#     return new_group


def create_items(
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type=None,
        shape_preset=DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        ref_transforms=[],
        matrices=[list(IDENTITY), ],
        scale=DEFAULT_SCALE,
        name='new_item#'):
    """Create Items."""
    # Log inputs ##############################################################
    LOGGER.debug('-' * 80)
    LOGGER.debug('transform_type: {}'.format(transform_type))
    LOGGER.debug('shape_type: {}'.format(shape_type))
    LOGGER.debug('shape_preset: {}'.format(shape_preset))
    LOGGER.debug('shape_direction: {}'.format(shape_direction))
    LOGGER.debug('ref_transforms: {}'.format(ref_transforms))
    LOGGER.debug('matrices: {}'.format(matrices))
    LOGGER.debug('scale: {}'.format(scale))
    LOGGER.debug('name: {}'.format(name))
    LOGGER.debug('-' * 80)
    ###########################################################################

    transforms = []
    if transform_type and matrices:
        LOGGER.debug(
            'matrices provided and no ref transform. Using matrices...')
        for matrix in matrices:
            transform = create_item(
                transform_type=transform_type,
                shape_type=shape_type,
                shape_preset=shape_preset,
                shape_direction=shape_direction,
                scale=scale,
                ref_transform='',
                matrix=matrix,
                name=name,
            )
            transforms.append(transform)
    elif ref_transforms and not matrices:
        LOGGER.debug(
            'ref transforms provided. Using ref transforms...')
        for ref_transform in ref_transforms:
            transforms.append(ref_transform)

    LOGGER.debug('transforms: {}'.format(transforms))
    return transforms


def create_preset_curve(
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_direction=DEFAULT_DIRECTION,
        scale=DEFAULT_SCALE,
        name='new_preset_curve#'):
    """Create a controller using create_item function."""
    # Log inputs ##############################################################
    LOGGER.debug('-' * 80)
    LOGGER.debug('shape_preset: {}'.format(shape_preset))
    LOGGER.debug('transform_type: {}'.format(transform_type))
    LOGGER.debug('shape_direction: {}'.format(shape_direction))
    LOGGER.debug('scale: {}'.format(scale))
    LOGGER.debug('name: {}'.format(name))
    LOGGER.debug('-' * 80)
    ###########################################################################
    preset_curve = create_item(
        transform_type=transform_type,
        shape_type='nurbsCurve',
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        scale=scale,
        ref_transform=None,
        matrix=list(IDENTITY),
        name=name)
    return preset_curve


def create_controller(
        name='new_controller#',
        side=None,
        parent=None,
        shape_preset=DEFAULT_CONTROLLER,
        shape_direction=DEFAULT_DIRECTION,
        scale=DEFAULT_SCALE,
        naming_convention=DEFAULT_NAMING_CONVENTION
):
    return create_item(
        shape_type='nurbsCurve',
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        scale=scale,
        parent=parent,
        name=naming_convention.get_name(
            core_name=name, item_type='controller', side=side))


def create_locator(
        name='new_locator#',
        transform_reference=None,
        parent=None,
        matrix=list(IDENTITY),
        naming_convention=DEFAULT_NAMING_CONVENTION,
        scale=DEFAULT_SCALE,
        transform_type=DEFAULT_TRANSFORM_TYPE,
):
    locator = create_item(
        name=name,
        shape_type='locator',
        ref_transform=None,
        parent=parent,
        matrix=matrix,
        naming_convention=naming_convention,
        scale=scale,
        transform_type=DEFAULT_TRANSFORM_TYPE,
    )

    """
    shape_type='locator',
        name=name,
        transform_reference=transform_reference,
        parent=parent
    """
    LOGGER.debug('locator: {}'.format(locator))
    return locator
