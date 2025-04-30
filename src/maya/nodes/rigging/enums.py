from enum import Enum

from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.xforms.enums import MayaXform


class RigDagType(Enum):
    """
    Enum class of Rig Element labels such as controller, guide, frame or pole
    vector
    """
    # region Transforms
    TRANSFORM = MayaXform.TRANSFORM.value
    GROUP = 'group'
    NULL = 'null'
    # endregion
    # region Nurbs Curves
    NURBS_CURVE = MayaShapeType.NURBS_CURVE.value
    CONTROLLER = MayaDgType.CONTROLLER.value
    SYS_CONTROLLER = 'sys_controller'
    GUIDE_LOCK = 'guide_lock'
    PRESET_CURVE = 'preset_curve'
    FRAME = 'frame'
    # endregion
    # region Joints
    JOINT = MayaXform.JOINT.value
    BASE_JOINT = 'base_joint'
    FK_JOINT = 'fk_joint'
    IK_JOINT = 'ik_joint'
    SKIN_JOINT = 'skin_joint'
    # endregion
    # region Locators
    LOCATOR = MayaShapeType.LOCATOR.value
    POLE_VECTOR = 'pole_vector'
    RIVET = 'rivet'
    # endregion
    # region Nurbs Surfaces
    GUIDE = 'guide'
    EYE_GUIDE = 'eye_guide'
    # endregion
    # region Meshes
    INPUT_BS = 'input_bs'
    OUTPUT_BS = 'output_bs'
    SKIN_PROXY = 'skin_proxy'
    SYSTEM_MSH = 'system_msh'
    # endregion
    # region Pymonk
    LIMB = 'limb'
    # endregion

    # unused?
    LOC_UP = 'loc_up'


class RigDgType(Enum):
    BLEND_SHAPE_NODE = 'blendShape_node'
    # external plugins
    BCS_NODE = 'bcs_node'
