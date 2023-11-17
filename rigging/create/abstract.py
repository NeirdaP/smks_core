import pymel.core as pm


from smks_core.exceptions import TransformError

from smks_core.logging import LOGGER

from smks_core.utils.maya.pymel_tools import get_pymel_item
from smks_core.utils.maya.shapes import SHAPE_TYPES
from smks_core.utils.maya.xforms import IDENTITY
from smks_core.utils.maya.xforms import TRANSFORM_TYPES, PM_TRANSFORM_TYPES

from smks_core.rigging import DEFAULT_AIM_AXIS
from smks_core.rigging import DEFAULT_SCALE
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE, DEFAULT_CONTROLLER
from smks_core.rigging.create.transform import create_transform
from smks_core.rigging.create.shape import create_shape


def dag_node(
        name='new_item#',
        parent=None,
        shape_type=None,
        matrix=tuple(IDENTITY),
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        line_width=-1):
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
        transform = create_transform(transform_type=transform_type, name=name,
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
