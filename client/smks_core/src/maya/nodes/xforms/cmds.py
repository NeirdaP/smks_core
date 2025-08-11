# Standard Libraries
from typing import List

# Maya
from maya import cmds, cmds as mc

# Core - Maya
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.maths.constants import MIRROR_VECTOR

# Core - Python
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.maths.vectors.utils import get_mirror_local_position
from smks_core.src.python.object_types import check_type


TYPED_TRANSFORMS_TYPES = (MayaXform.TRANSFORM, MayaXform.JOINT)
TYPED_OPTIONAL_TRANSFORMS_TYPES = (None, ) + TYPED_TRANSFORMS_TYPES

TRANSFORM_TYPES = tuple(_.value for _ in TYPED_TRANSFORMS_TYPES)
OPTIONAL_TRANSFORM_TYPES = ('none', ) + TRANSFORM_TYPES


def get_item_position(item):
    if len(cmds.ls(item, fl=True)) != 1:
        raise RuntimeError('Please provide only a single item')
    return cmds.xform(item, q=True, ws=True, t=True)


def set_world_matrix(transform_name: str, matrix: List[float]):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        matrix: list of 16 floats that represents a matrix.
    """
    cmds.xform(transform_name, ws=True, matrix=matrix)
    # pm.refresh()


def update_matrix_position(origin_matrix, new_position):
    assert len(new_position) == 3, f'Expected a 3 dimensional vector position,'\
                                   f' got: {new_position} of type: ' \
                                   f'{type(new_position)}.'
    length = len(origin_matrix)
    assert length == 16, f'Expected a 16 components matrix, got: {length}.'

    output_matrix = list(origin_matrix)
    output_matrix[12:15] = new_position

    length = len(output_matrix)
    assert length == 16, f'Invalid output_matrix size: {length}.'
    return output_matrix


def get_all_transforms():
    """
    Get all transforms

    :return: a list of all scene transform nodes
    :rtype: List
    """
    return mc.ls(type='transform')


def get_world_position(transform: str) -> Vector3:
    return Vector3(*cmds.xform(transform, q=True, ws=True, t=True))


def get_local_orientation(transform: str) -> Vector3:
    return Vector3(*cmds.xform(transform, q=True, ws=False, ro=True))


def get_world_matrix(transform: str) -> List[float]:
    return cmds.xform(transform, q=True, ws=True, matrix=True)


def get_mirror_position(item: str, parent: str,
                        mirror_vector: Vector3=MIRROR_VECTOR) -> Vector3:
    """
    Return a mirror position based on item's world position minus
    mirror_parent's world position, multiplied by mirror_direction
    Args:
        item:
        parent:
        mirror_vector: to be multiplied with x, y, z positions.

    Returns:
    """
    check_type(item, str, 'item')
    check_type(parent, str, 'parent')
    check_type(mirror_vector, Vector3, 'mirror_vector')
    # check_maya_()  # TODO - check maya node type
    return get_mirror_local_position(get_world_position(item), mirror_vector,
                                     get_world_position(parent))


def check_joint_rotations_are_null(maya_transform: str):
    """

    Args:
        maya_transform:

    Raises:
        ValueError: if local rotations are not 0, 0, 0.

    """
    # value = cmds.getAttr(f'{maya_transform}.r')
    orientation = get_local_orientation(maya_transform)
    expected = (0,) * 3
    if not tuple(orientation) == expected:
        raise ValueError(f'Expected orientation: {expected} from '
                         f'maya_transform: {maya_transform}, got: '
                         f'{orientation}.')


def reset_xform(maya_transform: str, t=True, r=True, s=True):
    check_type(maya_transform, str, 'maya_transform')
    cmds.makeIdentity(maya_transform, t=t, r=r, s=s, apply=True)

