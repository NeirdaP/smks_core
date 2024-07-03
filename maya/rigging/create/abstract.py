import pymel.core as pm


from smks_core.exceptions import TransformError
from smks_core.logging import LOGGER

from smks_core.maya.pymel.get import get_pymel_item
from smks_core.maya.rigging.create.config import DefaultNames
from smks_core.maya.shapes import SHAPE_TYPES
from smks_core.maya.xforms.constants import IDENTITY
from smks_core.maya.xforms.cmds import TRANSFORM_TYPES
from smks_core.maya.xforms.pymel import PM_TRANSFORM_TYPES

from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_CONTROLLER)
from smks_core.maya.rigging.create.shape import create_shape


def _create_transform(transform_type, name=DefaultNames.TRANSFORM,
                      parent=None):
    """Create a transform node with the given transform type and name. If
    both new_transform and parent are joints, automatically connect parent's
    scale into new_transform's inverseScale attribute."""
    new_transform = pm.createNode(transform_type, name=name, parent=parent)
    if all([isinstance(_, pm.nt.Joint) for _ in (new_transform, parent)]):
        try:
            pm.connectAttr(parent.scale, new_transform.inverseScale)
        except Exception as e:
            LOGGER.warning(str(e))
    return new_transform


def dag_node(name='new_item#', parent=None, shape_type=None,
             matrix=tuple(IDENTITY), scale=DEFAULT_SCALE,
             shape_direction=DEFAULT_AIM_AXIS, shape_preset=DEFAULT_CONTROLLER,
             transform_type=DEFAULT_TRANSFORM_TYPE, line_width=-1):

    # Check inputs ############################################################
    if not transform_type and not parent:
        raise TransformError(f"Expected either a transform_type or a parent, "
                             f"got: {transform_type}, {parent}.")

    if transform_type and transform_type not in TRANSFORM_TYPES:
        raise TypeError(f"Expected a transform of type {TRANSFORM_TYPES}, "
                        f"got: {transform_type}.")

    if shape_type and shape_type not in SHAPE_TYPES:
        raise TypeError(f"Expected a shape of type {SHAPE_TYPES}, got: "
                        f"{shape_type}.")

    # Create transform ####################################################
    if transform_type:
        transform = _create_transform(transform_type=transform_type, name=name,
                                      parent=parent)
        if matrix:
            length = len(matrix)
            if length != 16:
                raise ValueError(f'matrix had invalid size {length}')
            pm.xform(transform, ws=True, matrix=matrix)
    elif parent:
        transform = get_pymel_item(parent)
        if not isinstance(transform, PM_TRANSFORM_TYPES):
            raise TypeError(f'Expected a ref_transform of type '
                            f'{TRANSFORM_TYPES}, got {transform.type()})')
    else:
        raise RuntimeError('Unable to define transform')

    # Create Shapes #######################################################
    shapes = []
    if shape_type and transform:
        shapes.append(create_shape(shape_type,
                                   transform=transform,
                                   shape_preset=shape_preset,
                                   shape_direction=shape_direction,
                                   scale=scale,
                                   name=transform,
                                   line_width=line_width))
    return transform


def dg_node(node_type, name):
    """
    Create and return a new Dependency Graph node
    :param node_type:
    :type node_type: str
    :param name:
    :type name: str
    :return: new dg node
    :rtype:
    """
    new_node = pm.createNode(node_type, name=name)
    return new_node
