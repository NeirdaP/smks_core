from typing import Tuple, List

from pymel import core as pm

from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.connections import \
    get_connected_make_nurb_sphere_nodes
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.python.maths_constants import AXES
from smks_core.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.maya.nodes.create.dag import dag_node, create_axes_locator_shape
from smks_core.maya.nodes.create.elements import RigElement
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_GUIDE_RADIUS)
from smks_core.maya.rigging.create.config import MIN_RADIUS


def create_eye_guide(core_name='new_guide_node#',
                     matrix: List[float]=None,
                     naming_convention: NamingConvention=None,
                     parent=None,
                     side=None,
                     extra_part: str=None,
                     scale: Tuple[float, float, float]=None,
                     shape_direction=None,
                     transform_type=None):
    """

    Args:
        core_name:
        matrix: Defaults to MAYA_IDENTITY.
        naming_convention:  Defaults to DEFAULT_NAMING_CONVENTION.
        parent:
        side:
        extra_part: Defaults to ''.
        scale: Defaults to DEFAULT_SCALE.
        shape_direction: Defaults to DEFAULT_AIM_AXIS.
        transform_type: Defaults to DEFAULT_TRANSFORM_TYPE.

    Returns:

    """
    if matrix is None:
        matrix = MAYA_IDENTITY

    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION

    if extra_part is None:
        extra_part = ''

    if scale is None:
        scale = DEFAULT_SCALE

    if shape_direction is None:
        shape_direction = DEFAULT_AIM_AXIS

    if transform_type is None:
        transform_type = DEFAULT_TRANSFORM_TYPE


    _rig_element = RigElement.GUIDE
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = transform_type if transform_type else (
        RigElement.transform_type(_rig_element))
    new_guide = dag_node(name=name, parent=parent,
                         shape_type=RigElement.NURBS_CURVE, matrix=matrix,
                         scale=scale, shape_direction=shape_direction,
                         shape_preset=ShapePreset.CUBE,
                         transform_type=transform_type)
    create_axes_locator_shape(new_guide)

    # Create leader radius attribute
    radius_attr = add_attr(new_guide, MayaAttributeType.DOUBLE, 'radius',
                           min_value=MIN_RADIUS, dv=DEFAULT_GUIDE_RADIUS)
    # Connect new leader radius attribute in the shapes size attributes
    shapes = new_guide.getShapes()
    for _shape in shapes:
        make_nurbs_sphere_nodes = get_connected_make_nurb_sphere_nodes(_shape)
        if make_nurbs_sphere_nodes:
            # shape is a nurbs sphere
            for make_nurbs_sphere_node in make_nurbs_sphere_nodes:
                pm.connectAttr(radius_attr, make_nurbs_sphere_node.radius)
        else:
            # shape is a locator
            for axis in [_.upper() for _ in AXES]:
                attribute_name = f'localScale{axis}'
                # check if shape has required attribute
                attr_full_name = f'{_shape}.{attribute_name}'
                attr_exists = pm.objExists(attr_full_name)
                if attr_exists:
                    shape_attr = pm.PyNode(attr_full_name)
                    # check if the attribute hase a non-negative value
                    if shape_attr.get() > 0:
                        # if so, connect it
                        pm.connectAttr(radius_attr, shape_attr)
    return new_guide
