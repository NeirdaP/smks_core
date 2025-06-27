from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.get.cmds import get_attribute_name
from smks_core.src.maya.nodes.dag.shapes.get.cmds import has_nurbs_shape
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import \
    MayaRootLimb
from smks_core.src.python.time import measure_elapsed_time


def is_guide_joint(item: str):
    LOGGER.info(f'Checking if item {item} is a guide joint...')
    try:
        attribute = f'{item}.{LimbAttribute.LIMB_PART_TYPE}'
        connections = set(cmds.listConnections(attribute, p=True) or [])

        return any([LimbAttribute.GUIDE_JOINTS
                    in get_attribute_name(connection)
                    for connection in connections])
    except Exception as e:
        LOGGER.warning(str(e))
        return False


@measure_elapsed_time
def get_selected_guide_joints(recursive: bool = True):
    joints = cmds.ls('*_jnt', type=MayaXform.JOINT.value,
                     recursive=recursive, sl=True)
    LOGGER.info(f'Found {len(joints)} joints with the jnt suffix.')
    nurbs_joints = [_ for _ in joints if has_nurbs_shape(_)]
    guide_joints = [_ for _ in nurbs_joints if is_guide_joint(_)]
    LOGGER.info(f'Found {len(guide_joints)} guide_joints.')
    return guide_joints


def _get_best_right_handed_guide_joints_parent(parent: MayaLimb,
                                               root: MayaRootLimb):
    if not parent.is_root:
        return parent.last_guide_joint
    return root.guide_joints_grp


def _get_best_left_handed_guide_joints_parent(parent: MayaLimb,
                                              root: MayaRootLimb):
    if not parent.is_root:
        gj_parent = parent.left_handed_guide_joints_parent
        if gj_parent:  # (gj_parent can be None)
            return gj_parent
    return root.left_handed_guide_joints_grp


def get_best_guide_joints_parent(limb, parent, root):
    LOGGER.info(f'Getting parent_limb_guide_joint for: {limb}')
    if not parent:
        LOGGER.info(f'No parent, returning None.')
        return None

    if limb.is_valid_left_handed:
        gj_parent = _get_best_left_handed_guide_joints_parent(parent, root)
    else:
        gj_parent = _get_best_right_handed_guide_joints_parent(parent, root)
    LOGGER.info(f'gj_parent: {gj_parent}')
    return gj_parent
