from enum import Enum

from smks_core.maya.enums import MayaSide


class RiggingNodeType:
    """
    Enumeration of every custom rigging types used at Supamonks for rigging.
    Extends regular Maya classical concepts.
    """
    INPUT_BS = 'input_bs'
    OUTPUT_BS = 'output_bs'
    MODEL_LOC = 'model_loc'
    NULL = 'null'
    GROUP = 'group'
    LOC_UP = 'loc_up'
    POLE_VECTOR = 'pole_vector'
    SKIN_JOINT = 'skin_joint'
    BASE_JOINT = 'base_joint'
    SYS_CONTROLLER = 'sys_controller'
    FK_JOINT = 'fk_joint'
    IK_JOINT = 'ik_joint'
    SYSTEM_MSH = 'system_msh'
    SKIN_PROXY = 'skin_proxy'
    RIVET = 'rivet'
    BLENDSHAPE_NODE = 'blendShape_node'
    SELECTION_SET = 'selection_set'
    OBJECT_SET = 'object_set'
    # Pymonk
    LIMB = 'limb'
    GUIDE = 'guide'
    GUIDE_LOCK = 'guide_lock'

    # External
    BCS_NODE = 'bcs_node'


class SupaSide:
    CENTER = str(MayaSide.CENTER).lower()
    LEFT = str(MayaSide.LEFT).lower()
    RIGHT = str(MayaSide.RIGHT).lower()
    NONE = str(MayaSide.NONE).lower()
    EXPLICIT_CENTER = 'explicit_center'
    SPECIAL_CENTER = 'special_center'


class CoreElement:
    """
    Enum listing core elements (especially for special_core_names property)
    """
    RIG_ROOT = 'rig_root'
    ASSET = 'asset'
    FIRST_CTRL = 'first_controller'
    SECOND_CTRL = 'second_controller'
    THIRD_CTRL = 'third_controller'
