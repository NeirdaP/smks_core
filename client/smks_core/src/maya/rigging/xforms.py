import pprint

import maya.cmds as mc
import maya.api.OpenMaya as om
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_UP_AXIS)

# Core - Pymel


def get_name_without_suffix(name, suffix):
    index = name.find(suffix)
    if index > -1:
        return name[:index]
    else:
        LOGGER.warning("Unable to find suffix '{suffix}' in string '{name}'")
        return name


def constraint_snap(item_to_snap, target_item, delete_const=True):
    p_const = pm.parentConstraint(target_item, item_to_snap)
    if delete_const:
        pm.delete(p_const)


def get_matching_target_item(item, target_suffix='_new_loc'):
    target_item = item + target_suffix
    return target_item


def get_matching_item_to_snap(item, target_suffix='_new_loc'):
    item_to_snap = get_name_without_suffix(item, target_suffix)
    return item_to_snap


def get_lookat_matrix(center, aim_target_position, up_target_position,
                      aim_axis=DEFAULT_AIM_AXIS, up_axis=DEFAULT_UP_AXIS):
    """
    Return a matrix from given center with a look at orientation
    :param center:
    :type center:
    :param aim_target_position: aim targets's world position
    :type aim_target_position: tuple, list
    :param up_target_position: up target's world position
    :type up_target_position: tuple, list
    :param aim_axis: default_aim_axis
    :type aim_axis: tuple
    :param up_axis: default_up_axis
    :type up_axis: tuple
    """

    # matrix = list(IDENTITY)
    nodes = []
    if not aim_target_position:
        aim_target_position = [c + aim_axis[i] for i, c in enumerate(center)]

    if not up_target_position:
        up_target_position = [c + up_axis[i] for i, c in enumerate(center)]

    settings = (('center', center),
                ('aim', aim_target_position),
                ('up', up_target_position))
    for name, position in settings:
        node = mc.createNode(MayaXform.TRANSFORM.value,
                             name=f'lookat_{name}_tmp')
        shape = mc.createNode(MayaShapeType.LOCATOR.value, parent=node,
                              name=f'lookat_{name}_tmpShape')
        mc.xform(node, ws=True, t=position)
        nodes.append(node)
    center_object, aim_object, up_object = nodes

    mc.aimConstraint(aim_object,
                     center_object,
                     aimVector=aim_axis,
                     upVector=up_axis,
                     worldUpType='object',
                     worldUpObject=up_object)
    matrix = mc.xform(center_object, q=True, ws=True, matrix=True)

    mc.delete(nodes)

    return matrix


def aim_up_to_matrix(aim_vector, up_vector):
    aim = om.MVector(aim_vector[0], aim_vector[1], aim_vector[2]).normal()
    up = om.MVector(up_vector[0], up_vector[1], up_vector[2]).normal()

    # Calculer les axes X, Y et Z de la matrice de transformation
    x_axis = aim
    z_axis = (up ^ x_axis).normal()
    y_axis = (z_axis ^ x_axis).normal()

    # Créer une matrice de transformation à partir des axes X, Y et Z
    matrix = om.MMatrix([[x_axis.x, x_axis.y, x_axis.z, 0],
                         [y_axis.x, y_axis.y, y_axis.z, 0],
                         [z_axis.x, z_axis.y, z_axis.z, 0],
                         [0,        0,        0,        1]])
    return matrix


def position_to_matrix(position_vector):
    """
    Return an identity matrix (for orientation) with given position
    :param position_vector: 3D vector position (float, float, float)
    :type position_vector: tuple, list
    :return: identity matrix (for orientation) with given vector position
    :rtype: MMatrix
    """
    pos = om.MVector(*position_vector)
    matrix = [1, 0, 0, 0,
              0, 1, 0, 0,
              0, 0, 1, 0,
              pos.x, pos.y, pos.z, 1]
    return matrix


def get_world_position_attr(transform,
                            naming_convention=DEFAULT_NAMING_CONVENTION):
    node_type = MayaDgType.DECOMPOSE_MATRIX
    node_name = naming_convention.compute_name(f'{transform}_ws_pos',
                                               item_type=node_type)
    world_position_dm = pm.createNode(node_type, n=node_name)
    pm.connectAttr(transform.worldMatrix[0], world_position_dm.inputMatrix)
    return world_position_dm.outputTranslate


def get_delta_vector(ws_pos_a_attr, ws_pos_b_attr, core_name, extra_part='',
                     naming_convention=DEFAULT_NAMING_CONVENTION):

    node_type = MayaDgType.PLUS_MINUS_AVERAGE
    node_name = naming_convention.compute_name(f'{core_name}_delta',
                                               item_type=node_type,
                                               extra_part=extra_part)
    delta_pma = pm.createNode(node_type, n=node_name)
    delta_pma.operation.set(2)

    # subtract world space position a vector, from ws position b
    pm.connectAttr(ws_pos_b_attr, delta_pma.input3D[0])
    pm.connectAttr(ws_pos_a_attr, delta_pma.input3D[1])
    return delta_pma.output3D


def blend_vector(delta_vector, core_name,
                 scalar_factor=0.5, vector_blend_attr=None,
                 naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Blend a delta vector with a given core vector using a Multiply/Divide node.

    Args:
        delta_vector (str): The input vector to be blended.
        core_name (str): The core vector's name used for naming conventions.
        scalar_factor (float, optional): The scalar factor for blending.
        Defaults to 0.5.
        vector_blend_attr (str, optional): The vector attribute for blending.
        Defaults to None.
        naming_convention (NamingConvention, optional): The naming convention
        for creating node names. Defaults to DEFAULT_NAMING_CONVENTION.

    Returns:
        str: The name of the output vector attribute from the Multiply/Divide
        node.
    """
    node_type = MayaDgType.MULTIPLY_DIVIDE
    node_name = naming_convention.compute_name(f'{core_name}_blend_vector',
                                               item_type=node_type)
    blend_md = pm.createNode(node_type, n=node_name)
    pm.connectAttr(delta_vector, blend_md.input1)
    if vector_blend_attr:
        pm.connectAttr(vector_blend_attr, blend_md.input2X)
        pm.connectAttr(vector_blend_attr, blend_md.input2Y)
        pm.connectAttr(vector_blend_attr, blend_md.input2Z)
    else:
        blend_md.input2.set(*(scalar_factor, ) * 3)

    return blend_md.output

def get_offset_vector(vector_a, vector_b, core_name,
                      naming_convention = DEFAULT_NAMING_CONVENTION):
    """
    Calculate the offset vector between two input vectors.

    This function creates a PlusMinusAverage (PMA) node to calculate the offset
    vector between two input vectors (`vector_a` and `vector_b`). The result
    represents the difference between the world space positions of the vectors.

    Args:
        vector_a (str): The first input vector attribute.
        vector_b (str): The second input vector attribute.
        core_name (str): The core name used for naming conventions.
        naming_convention (NamingConvention, optional): The naming convention
            for creating node names. Defaults to DEFAULT_NAMING_CONVENTION.

    Returns:
        str: The name of the output 3D vector attribute representing the offset
            vector.

    Example:
        get_offset_vector('transformA.worldPosition',
                          'transformB.worldPosition', 'offsetAB')
        # Returns the name of the output 3D vector attribute representing the
            offset
        # between the world positions of transformA and transformB.
    """

    node_type = MayaDgType.PLUS_MINUS_AVERAGE
    node_name = naming_convention.compute_name(f'{core_name}_origin_offset',
                                               item_type = node_type)
    sum_pma = pm.createNode(node_type, n=node_name)
    sum_pma.operation.set(1)  # set to sum

    # subtract world space position a vector, from ws position b
    pm.connectAttr(vector_a, sum_pma.input3D[0])
    pm.connectAttr(vector_b, sum_pma.input3D[1])

    return sum_pma.output3D


def transform_point(obj_name, point, axis, translation_amount):
    """
    Function to transform a point along given axis.
    Args:
        obj_name:
        point:
        axis:
        translation_amount:

    Returns:

    """
    # Get the local transformation matrix of the object
    matrix = pm.xform(obj_name, query=True, matrix=True, worldSpace=False)

    # Convert the matrix to an MMatrix
    matrix_obj = om.MMatrix(matrix)
    axis = om.MVector(axis)

    # Create a translation matrix along the axis
    translation_matrix = om.MMatrix()
    translation_matrix.setElement(3, 0, translation_amount * axis.x)
    translation_matrix.setElement(3, 1, translation_amount * axis.y)
    translation_matrix.setElement(3, 2, translation_amount * axis.z)

    # Multiply the matrices
    result_matrix = matrix_obj * translation_matrix
    print('matrix_obj: ')
    pprint.pprint(matrix_obj)

    print('translation_matrix: ')
    pprint.pprint(translation_matrix)

    print('result_matrix: ')
    pprint.pprint(result_matrix)

    # Extract the result as a list
    result_matrix_list = list(result_matrix)
    print('result_matrix_list: ')
    pprint.pprint(result_matrix_list)

    # Apply the transformation to the point
    transformed_point = pm.pointPosition(point, world=False)
    pm.xform(point, translation=transformed_point, matrix=result_matrix_list,
             worldSpace=False)
