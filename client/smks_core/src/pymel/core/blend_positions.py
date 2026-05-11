from pymel import core as pm

from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.core.nodes.attributes.enums import MayaAttributeType
from smks_core.src.pymel.core.nodes.utils import (get_world_position_attr,
                                                  get_delta_vector)
from smks_core.src.pymel.core.nodes.dg.utils import (get_offset_vector,
                                                     blend_vector)
from smks_core.src.pymel.core.nodes.attributes.utils import add_attr


def blend_positions(transform_a, transform_b, output_transform=None,
                   naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Blend the positions of two transforms and output the result.

    This function blends the world positions of two transforms (`transform_a`
    and `transform_b`)
    and drivers the position of an output transform that represents the
    blended position. If not output_transform is provided, a new one is created.

    Args:
        transform_a (PyNode): The first transform node.
        transform_b (PyNode): The second transform node.
        output_transform (PyNode, optional): The output transform node. If not
        provided, a new locator named '{transform_a}_{transform_b}_blend_loc'
        will be created.
        naming_convention (NamingConvention, optional): The naming convention
        for creating node names. Defaults to DEFAULT_NAMING_CONVENTION.

    Returns:
        PyNode: The output transform node containing the blended position.

    Example:
        blend_positions(transform_a, transform_b)
        # Returns a new locator named 'transformA_transformB_blend_loc'
        # representing the blended position of transform_a and transform_b.
    """
    # get world_pos_a
    ws_pos_a_attr = get_world_position_attr(transform_a,
                                            naming_convention=naming_convention)

    # get world pos b
    ws_pos_b_attr = get_world_position_attr(transform_b,
                                            naming_convention=naming_convention)
    core_name = f'{transform_a}'
    full_name = f'{transform_a}_{transform_b}'

    if output_transform is None:
        output_transform = pm.spaceLocator(n=f'{full_name}_blend_loc')
    vector_blend_attr = add_attr(output_transform,
                                 attr_type=MayaAttributeType.DOUBLE,
                                 ln='blend_position')

    delta_vector_attr = get_delta_vector(ws_pos_a_attr, ws_pos_b_attr,
                                         core_name, extra_part=str(transform_b),
                                         naming_convention=naming_convention)
    mid_blended_vector_attr = blend_vector(delta_vector_attr,
                                           core_name='mid',
                                           scalar_factor=0.5,
                                           vector_blend_attr=vector_blend_attr,
                                           naming_convention=naming_convention)
    output_position_attr = get_offset_vector(ws_pos_a_attr,
                                             mid_blended_vector_attr,
                                             core_name=transform_a.nodeName(
                                                 stripNamespace=True))
    pm.connectAttr(output_position_attr, output_transform.t)
    return output_transform
