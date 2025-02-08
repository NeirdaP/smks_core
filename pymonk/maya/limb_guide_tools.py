from collections import OrderedDict
from typing import List, Optional

from maya import cmds
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER, get_
from smks_core.maya.create.guide_lock import create_guide_lock
from smks_core.maya.decorators import undoable
from smks_core.maya.display import set_color
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)

from smks_core.maya.naming_conventions.sides import SideName
from smks_core.maya.nodes.attributes.lock import (lock_item_xforms,
                                                  unlock_item_xforms)
from smks_core.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.maya.nodes.shapes.tools import mirror_nurbs_curve

from smks_core.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.maya.nodes.xforms.cmds import get_world_matrix, set_world_matrix
from smks_core.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE
from smks_core.maya.shaders import assign_lambert
from smks_core.pymonk.enums.guides_enum import GuideType
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError)

from smks_core.pymonk.exceptions.limbs.guides import (NoGuidesError,
                                                      TipGuideError)
from smks_core.pymonk.exceptions.shapes import MissingShapeError
from smks_core.pymonk.maya.limb_tools import get_related_limb
from smks_core.pymonk.maya.builders.enums import GuideColorName
from smks_core.pymonk.maya.guide_tools import (restore_guides_placement,
                                               restore_guide_joints_radius)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.shaders.guide_shaders import (
    get_guide_shader_from_side, get_guide_shader_from_type)

from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs

from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.python.object_types import check_type


def is_guide(item):
    LOGGER.info(f'Checking if item {item} is a guide...')
    try:
        attribute = f'{item}.{LimbAttribute.LIMB_PART_TYPE}'
        connections = set(pm.listConnections(attribute, p=True))
        return any([LimbAttribute.GUIDES in connection.attrName()
                    for connection in connections])
    except pm.MayaAttributeError:
        return False


def is_guide_lock(item):
    LOGGER.info(f'{get_(0)}Checking if item: {item} is a guide_lock...')
    LOGGER.info(f'{get_(1)}Listing constrains...')
    for constraint in pm.listConnections(f'{item}', p=False,
                                         type='constraint'):
        LOGGER.info(f'{get_(2)}- {constraint}')
        for connection in pm.listConnections(constraint, p=False,
                                             type='transform'):
            if is_guide(connection):
                LOGGER.info(f'{get_(3)}connection: {connection} is a '
                            f'guide!')
                return connection
    return False


def get_guides_from_locks(guide_locks):
    guides = []
    LOGGER.info(f'Returning guides from {len(guide_locks)} guide_locks...')
    for guide_lock in guide_locks:
        guides.append(is_guide_lock(guide_lock))
    return guides


def _lock_guide(guide: str, guide_locks_grp):
    LOGGER.info(f'Locking guide {guide}...')
    # lock_item = create.locator(guide,
    #                            matrix=pm.xform(guide, q=True, ws=True,
    #                                            matrix=True),
    #                            parent=None,
    #                            extra_part='lock',
    #                            transform_type=DEFAULT_TRANSFORM_TYPE)
    radius = cmds.getAttr(f'{guide}.{LimbAttribute.RADIUS}')
    lock_item = create_guide_lock(guide, matrix=get_world_matrix(guide),
                                  parent=guide_locks_grp,  # extra_part='lock',
                                  scale=(radius * .75,) * 3,
                                  shape_preset=ShapePreset.AXES,
                                  line_width=PymonkEnum.CONTROLLER_WIDTH,
                                  transform_type=DEFAULT_TRANSFORM_TYPE)
    lock_item_name = f'{lock_item}'
    cmds.parentConstraint(lock_item_name, guide)

    lock_item_xforms(guide)
    set_color(lock_item_name, GuideColorName.LOCK_LOC)
    set_color(guide, GuideColorName.LOCKED)


def _get_guide_lock_transform(guide: str) -> Optional[str]:
    """
    Args:
        guide: locked guide node to get lock transform from.

    Returns:
        Name of the transform node that applies a constraint to guide.
    """
    constraints = set(cmds.listConnections(
            guide, s=True, d=False, type='constraint') or [])

    source_connections = set(cmds.listConnections(
            constraints, s=True, d=False, type='transform') or [])
    LOGGER.info(f'source_connections: {source_connections}')
    dest_connections = set(cmds.listConnections(
            constraints, s=False, d=True, type='transform') or [])
    LOGGER.info(f'dest_connections: {dest_connections}')
    transform = source_connections.difference(dest_connections)
    LOGGER.info(f'transform: {transform}')
    if not transform:
        return None
    return list(transform)[0]


def _get_guide_color_from_side(guide_side: SideName) -> GuideColorName:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        guide_side: guide side name

    Returns:
        Color name.
    """
    guide_colors = {SideName.CENTER: GuideColorName.BASE,
                    SideName.LEFT: GuideColorName.LEFT,
                    SideName.RIGHT : GuideColorName.RIGHT}
    return guide_colors.get(guide_side)


def _set_color_from_side(guide: Transform, side: SideName):
    guide_name = f'{guide}'
    set_color(guide_name, _get_guide_color_from_side(side))
    shader = get_guide_shader_from_side(side)
    assign_lambert([guide_name, ], shader, use_existing=True)


def _get_guide_type(limb: MayaLimb, guide: Transform) -> str:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        limb:
        guide: guide transform

    Returns:
        Color name.
    """
    if not guide:
        raise ValueError(f'Expected a guide, got: {guide}')

    if guide == limb.base_guide:
        return GuideType.BASE
    try:
        if guide == limb.tip_guide:
            return GuideType.TIP
    except MissingLimbModelAttributeError as e:
        LOGGER.debug(str(e))
    try:
        if guide == limb.up_guide:
            return GuideType.UP
    except MissingLimbModelAttributeError as e:
        LOGGER.debug(str(e))
    return GuideType.SPLIT


def _set_guide_color_from_type(limb, guide: Transform):
    guide_type = _get_guide_type(limb, guide)
    color = _get_guide_color_from_type(guide_type)
    shader = get_guide_shader_from_type(guide_type)
    guide_name = f'{guide}'
    set_color(guide_name, color_name=color)
    assign_lambert([guide_name, ], shader, use_existing=True)


def _unlock_guide(guide: str):
    """

    Args:
        guide:

    Returns:

    """
    LOGGER.info(f'Unlocking guide {guide}...')

    guide_lock = _get_guide_lock_transform(guide)
    if not guide_lock:
        LOGGER.info(f'guide {guide} is not locked.')
        return

    matrix = get_world_matrix(guide)
    cmds.delete(guide_lock)

    limb = get_related_limb(guide)
    set_guide_color(limb, guide)
    unlock_item_xforms(guide)
    set_world_matrix(guide, matrix)


def _is_tip_guide(item: Transform) -> bool:
    """
    Check the source connections from the limb_part_label attribute and
    verify that it's plugged into a tip_guide attribute.
    Args:
        item: item to verify as a tip_guide.

    Returns: True if connected to a tip_guide attribute.
    """
    connections = pm.listConnections(item.limb_part_label, s=True, d=False,
                                     p=True)
    return connections[0].attrName() == LimbAttribute.TIP_GUIDE


def _get_guide_color_from_type(guide_type: str) -> str:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        guide_type: guide type name (base, split, up or tip)

    Returns:
        Color name.
    """
    guide_colors = {GuideType.BASE: GuideColorName.BASE,
                    GuideType.TIP: GuideColorName.TIP,
                    GuideType.UP  : GuideColorName.UP,
                    GuideType.SPLIT: GuideColorName.SPLIT}
    return guide_colors.get(guide_type)


def set_follower_display(parent_tip_guide: Transform):
    """
    Define given parent_tip_guide as a follower, which means that user
    won't able to directly interact with it.
    Args:
        parent_tip_guide: parent limb's tip_guide.

    Raises:
        TipGuideError: if parent_tip_guide is not a tip_guide.
    """
    if not _is_tip_guide(parent_tip_guide):
        raise TipGuideError(f'Expected a tip guide, got: '
                            f'{parent_tip_guide}')

    initial_value = parent_tip_guide.radius.get()
    parent_tip_guide.radius.set(initial_value * .5)
    for shape in parent_tip_guide.getShapes():
        shape.overrideEnabled.set(1)
        shape.overrideDisplayType.set(2)


@undoable
def lock_guides(guides: List[str], guide_locks_grp: str):
    [_lock_guide(guide, guide_locks_grp) for guide in guides]


@undoable
def unlock_guides(guides: List[str]):
    [_unlock_guide(guide) for guide in guides]


def set_guide_color(limb: MayaLimb, guide: Transform, side=None):
    """
    Assign both a wireframe (shape) color and a shader to the given guide.
    On three sides limbs a side should be provided.
    Args:
        limb:
        guide:
        side: this argument is mandatory on three sides limbs such as the
        Mouth.

    Returns:

    """
    limb_sides = limb.limb_sides
    if limb_sides == 1:
        # use type to color guides on single sided limbs
        _set_guide_color_from_type(limb, guide)
    elif limb_sides == 3:
        # use side to color guides on three sided limbs
        _set_color_from_side(guide, side=side)
    else:
        raise NotImplementedError(f'Expected a limb with either 1 or 3 '
                                  f'sides, got: {limb_sides}.')


def get_guides_matrices(limb: MayaLimb, recursive: bool=None):
    """
    Retrieve a dictionary containing world matrices or joint radii for
    guides and guide joints.

    Args:
        limb:
        recursive: Set to True to get elements recursively. Default: None.

    Returns:
        OrderedDict: A dictionary where keys are guide or guide_joint names
                     , and values are corresponding world matrices or joint
                     radii.

    Example:
        The method can be called like this:
        result = instance_of_class.get_guides_matrix(recursive=True)
        print(result)
        {'guide1': matrix1, 'guide2': matrix2, 'joint1': radius1, 'joint2':
        radius2}
    """
    matrices_dict = OrderedDict()
    if limb.guides:
        for guide in limb.guide_names_for_placement:
            matrices_dict[guide] = get_world_matrix(guide)
        for guide_joint in limb.guide_joint_names:
            matrices_dict[guide_joint] = get_joint_radius(guide_joint)
        # TODO - Add followers connections ? (generally lost when
        #  rebuilding guides)

    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            matrices_dict.update(get_guides_matrices(child, recursive))
    return matrices_dict


def get_three_sided_limb_mirror_guide(
        guide: Transform, from_side: SideName,
        naming_convention: NamingConvention) -> PyNode:
    """
    For three sided limbs, allow to get the appropriate mirror guide.
    TODO - Change to avoid using a name based function.
    """
    mirror_name = naming_convention.get_mirror_name(f'{guide}', from_side)
    return PyNode(mirror_name)


def get_three_sided_limb_mirror_guides(
        guides_to_mirror: List[Transform], from_side: SideName,
        naming_convention: NamingConvention) -> List[PyNode]:
    mirror_guides = []
    for _ in guides_to_mirror:
        mirror_guide = get_three_sided_limb_mirror_guide(_, from_side,
                                                         naming_convention)
        mirror_guides.append(mirror_guide)
    return mirror_guides


def get_three_sided_limb_mirror_guide_joint(
        guide_joint, from_side: SideName,
        naming_convention: NamingConvention) -> PyNode:
    """
    TODO - Change to avoid using a name based function.
    Args:
        guide_joint:
        from_side:
        naming_convention:

    Returns:

    """
    mirror_name = naming_convention.get_mirror_name(f'{guide_joint}',
                                                    from_side)
    return PyNode(mirror_name)

def get_three_sided_limb_mirror_guide_joints(
        guide_joints_to_mirror: List[Transform], from_side: SideName,
        naming_convention: NamingConvention) -> List[PyNode]:
    _mirror_guide_joints = []
    for _ in guide_joints_to_mirror:
        mirror_guide = get_three_sided_limb_mirror_guide_joint(
                _, from_side, naming_convention)
        _mirror_guide_joints.append(mirror_guide)
    return _mirror_guide_joints


def set_guides_matrices(limb: MayaLimb, matrix_dict: OrderedDict,
                        recursive: bool=None):
    """
    Set the placement matrices and joint radii for guides and guide joints
    based on the provided dictionary.

    Args:
        limb:
        matrix_dict (dict or OrderedDict): A dictionary where keys are
        guide or guide_joint names, and values are corresponding world matrices
        or joint radii.
        recursive (bool, optional): If True, apply matrices to child elements
        recursively. Defaults to False.

    Raises:
        TypeError: If matrix_dict is not a dictionary or an ordered
        dictionary.
        NoGuidesError:

    Example:
        The method can be called like this:
        matrix_data = {'guide1': matrix1, 'guide2': matrix2,
        'joint1': radius1, 'joint2': radius2}
        instance_of_class.set_guides_matrix(matrix_data, recursive=True)
    """
    check_type(matrix_dict, (dict, OrderedDict))
    if not limb.guides:
        raise NoGuidesError(f'{limb} has no guides.')
    restore_guides_placement(limb.guide_names_for_placement, matrix_dict)
    restore_guide_joints_radius(limb.guide_joint_names, matrix_dict)
    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            set_guides_matrices(child, matrix_dict, recursive=recursive)


def mirror_guide_joints(guide_joints, _mirror_guide_joints):
    LOGGER.info(f'guide_joints: {guide_joints}')
    LOGGER.info(f'mirror_guide_joints: {_mirror_guide_joints}')

    for guide_joint, mirror_guide_joint in zip(
            guide_joints, _mirror_guide_joints):
        mirror_guide_joint.radius.set(guide_joint.radius.get())


def mirror_custom_shapes(guide_joints, _mirror_guide_joints):
    LOGGER.info(f'guide_joints: {guide_joints}')
    LOGGER.info(f'_mirror_guide_joints: {_mirror_guide_joints}')

    for guide_joint, mirror_guide_joint in zip(guide_joints,
                                               _mirror_guide_joints):
        mirror_guide_joint.radius.set(guide_joint.radius.get())
        source_shape = guide_joint.getShape()
        dest_shape = mirror_guide_joint.getShape()
        if not all([source_shape, dest_shape]):
            raise MissingShapeError('Expected both source and dest '
                                    f'shapes, got: {source_shape}, '
                                    f'{dest_shape} ')
        mirror_nurbs_curve(source_shape, dest_shape)
