from pymel import core as pm

from smks_core.logging import LOGGER, SPACE
from smks_core.maya.decorators import undoable
from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_CONTROLLER)
from smks_core.maya.rigging.create.animation_controllers import (
    create_preset_curve)
from smks_core.maya.rigging.create_multi import get_core_name_for_i_in_list
from smks_core.maya.shapes import delete_items_shapes
from smks_core.maya.xforms.constants import IDENTITY, DEFAULT_SCALE


@undoable
def preset_curves(core_names: list, matrices: list=None,
                  naming_convention=DEFAULT_NAMING_CONVENTION,
                  parents: list = None, side=None, scale=DEFAULT_SCALE,
                  shape_direction=DEFAULT_AIM_AXIS,
                  shape_preset=DEFAULT_CONTROLLER,
                  transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    valid_core_names_types = (list, tuple)
    if not isinstance(core_names, valid_core_names_types):
        raise TypeError('Expected core_names of type {}, got {}'.format(
            valid_core_names_types, type(core_names)))

    transforms = []
    if matrices:
        # Creating new transforms with shapes at specified locations (matrices)
        LOGGER.info('Using provided {} matrices...'.format(len(matrices)))

        if matrices and not transform_type:
            raise ValueError(
                'Expected a transform_type with matrices, got {}'.format(
                    transform_type))

        # Looping on matrices
        for i, matrix in enumerate(matrices):
            core_name = get_core_name_for_i_in_list(i, core_names)
            new_transform = create_preset_curve(
                    core_name=core_name, matrix=matrix,
                    naming_convention=naming_convention, parent=None,
                    side=side, scale=scale, shape_direction=shape_direction,
                    shape_preset=shape_preset,
                    transform_type=DEFAULT_TRANSFORM_TYPE)
            transforms.append(new_transform)
    else:
        if transform_type is None:
            transform_type = DEFAULT_TRANSFORM_TYPE
        if parents:
            # Creating new transforms and shapes
            # Looping on parents
            for i, parent in enumerate(parents):
                core_name = get_core_name_for_i_in_list(i, core_names)
                new_transform = create_preset_curve(
                        core_name=core_name, matrix=list(IDENTITY),
                        naming_convention=naming_convention, parent=parent,
                        side=side, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        transform_type=transform_type)
                transforms.append(new_transform)
        else:
            LOGGER.warning('parents: {}'.format(parents))
            if core_names:
                for i, core_name in enumerate(core_names):
                    new_transform = create_preset_curve(
                        core_name=core_name, matrix=list(IDENTITY),
                            naming_convention=naming_convention, parent=parent,
                            side=side, scale=scale,
                            shape_direction=shape_direction,
                            shape_preset=shape_preset,
                            transform_type=transform_type)
                    transforms.append(new_transform)
            else:
                raise RuntimeError('Unexpected transform creation mode')
    if not transforms:
        raise RuntimeError('No transform created.')
    return transforms


@undoable
def update_with_nurbs(items, replace=False,
                      naming_convention=DEFAULT_NAMING_CONVENTION,
                      scale=DEFAULT_SCALE, shape_direction=DEFAULT_AIM_AXIS,
                      shape_preset=DEFAULT_CONTROLLER):
    if not isinstance(items, (list, tuple)):
        raise TypeError('Expected an items argument of type {}, got {}'.format(
            (list, tuple), type(items)))
    if replace:
        delete_items_shapes(items)
    new_curve_transforms = preset_curves(core_names=[], matrices=[],
                                         naming_convention=naming_convention,
                                         parents=items, side=None, scale=scale,
                                         shape_direction=shape_direction,
                                         shape_preset=shape_preset,
                                         transform_type=None)
    for item, new_curve_transform in zip(items, new_curve_transforms):
        shapes = new_curve_transform.getShapes()
        pm.parent(shapes, item, s=True, r=True)
        for i, shape in enumerate(shapes):
            pm.rename(shape, f'{item.nodeName()}{i + 1}Shape')

        remaining_shapes = new_curve_transform.getShapes()
        relatives = new_curve_transform.listRelatives(ad=True)
        assert not remaining_shapes, (
            f'temporary transform new_curve_transform {new_curve_transform} '
            f'still has remaining shapes: {remaining_shapes}.')
        assert not relatives, (f'temporary transform new_curve_transform '
                               f'{new_curve_transform} has unexpected '
                               f'relatives: {relatives}.')
        pm.delete(new_curve_transform)

    LOGGER.debug(f'{SPACE}updated {len(items)} items.')
    LOGGER.debug(f'{SPACE}results: {items}')
    return items
