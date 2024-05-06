import traceback
import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.decorators import undoable
from smks_core.maya.rigging.create.animation_controllers import create_preset_curve
from smks_core.maya.rigging.create.transforms import create_transform
from smks_core.maya.xforms import IDENTITY

from smks_core.maya.rigging.config import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                           DEFAULT_TRANSFORM_TYPE,
                                           DEFAULT_CONTROLLER)
from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION


#  __  __       _ _   _
# |  \/  |_   _| | |_(_)
# | |\/| | | | | | __| |
# | |  | | |_| | | |_| |
# |_|  |_|\__,_|_|\__|_|
#
def multi(func):
    """
    Decorator that allows using un function on a list instead of a single
    argument.
    """

    def inner(items, *args, **kwargs):
        multi_result = []
        for item in items:
            try:
                result = func(item, *args, **kwargs)
                multi_result.append(result)
            except Exception as e:
                LOGGER.warning(str(e))
                pm.undoInfo(closeChunk=True)
                if pm.undoInfo():
                    pm.undo()
                traceback.print_exc()
                raise e

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    try:
        return inner
    except Exception as e:
        raise e


@undoable
def transform(
        core_names,
        matrices=[],
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    valid_core_names_types = (list, tuple)
    if not isinstance(core_names, valid_core_names_types):
        raise TypeError('Expected core_names of type {}, got {}'.format(
            valid_core_names_types, type(core_names)))
    transforms = []
    for i, core_name in enumerate(core_names):
        if len(matrices) == len(core_names):
            matrix = matrices[i]
        else:
            matrix = list(IDENTITY)
        new_transform = create_transform(
            core_name=core_name,
            matrix=matrix,
            naming_convention=naming_convention,
            parent=None,
            side=None,
            scale=scale)
        transforms.append(new_transform)
    return transforms


def get_core_name(i, core_names):
    if not core_names:
        return None
    elif len(core_names) == 1:
        core_name = '{}{}'.format(core_names[0], i)
    else:
        core_name = core_names[i]
    LOGGER.info('returning core_name: {}'.format(core_name))
    return core_name


@undoable
def preset_curves(core_names=[], matrices=[],
                  naming_convention=DEFAULT_NAMING_CONVENTION, parents=[],
                  side=None, scale=DEFAULT_SCALE,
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
            core_name = get_core_name(i, core_names)
            new_transform = create_preset_curve(core_name=core_name,
                                                matrix=matrix,
                                                naming_convention=naming_convention,
                                                parent=None, side=side, scale=scale,
                                                shape_direction=shape_direction,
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
                core_name = get_core_name(i, core_names)
                new_transform = create_preset_curve(core_name=core_name,
                                                    matrix=list(IDENTITY),
                                                    naming_convention=naming_convention,
                                                    parent=parent, side=side,
                                                    scale=scale,
                                                    shape_direction=shape_direction,
                                                    shape_preset=shape_preset,
                                                    transform_type=transform_type)
                transforms.append(new_transform)
        else:
            LOGGER.warning('parents: {}'.format(parents))
            if core_names:
                for i, core_name in enumerate(core_names):
                    new_transform = create_preset_curve(
                        core_name=core_name,
                        matrix=list(IDENTITY),
                        naming_convention=naming_convention,
                        parent=parent,
                        side=side,
                        scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        transform_type=transform_type)
                    transforms.append(new_transform)
            else:
                raise RuntimeError('Unexpected transform creation mode')
    if not transforms:
        raise RuntimeError('No transform created.')
    return transforms
