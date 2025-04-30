from maya import cmds

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.get.cmds import get_attribute_name
from smks_core.src.maya.nodes.dag.shapes.get.cmds import has_nurbs_shape
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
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
