from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.dag.shapes.nurbs import get_curve_scripts
from smks_core.src.maya.nodes.dag.shapes.tools import mirror_nurbs_curve
from smks_core.src.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.src.pymonk.core.exceptions.shapes import MissingShapeError
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_children_limbs
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_recursive_decorators import \
    from_parent_to_children
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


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


def mirror_guide_joints(guide_joints, _mirror_guide_joints):
    LOGGER.info(f'guide_joints: {guide_joints}')
    LOGGER.info(f'mirror_guide_joints: {_mirror_guide_joints}')

    for guide_joint, mirror_guide_joint in zip(
            guide_joints, _mirror_guide_joints):
        mirror_guide_joint.radius.set(guide_joint.radius.get())


def get_guide_joints_shape_data(limb: MayaLimb, recursive: bool=None):
    if recursive is None:
        recursive = False
    shapes_dict = get_curve_scripts(limb.guide_joints)
    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            shapes_dict.update(
                    get_guide_joints_shape_data(child, recursive))
    return shapes_dict


@from_parent_to_children
def set_guide_joints_shape_data_recursively(limb, shape_data_dict):
    set_items_shape_data(limb.guide_joints, shape_data_dict)
