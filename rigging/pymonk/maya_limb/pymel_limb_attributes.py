from smks_core.utils.maya.attributes.attribute_types import MayaAttributeTypes
from .attribute_model import AttributeModel


class AttributesEnum:
    # Short integer  attributes
    GLOBAL_INDEX = AttributeModel('global_index')
    INCREMENT = AttributeModel('increment')
    SEGMENTS = AttributeModel(
        'segments', attribute_type=MayaAttributeTypes.SHORT,
        tooltip='Amount of sub-parts the limb should have.')
    LIMB_SIDES = AttributeModel('limb_sides')
    AUTO_FOLLOW = AttributeModel('auto_follow')
    AUTO_MIRROR = AttributeModel('auto_mirror')
    FK_ORIENT_SWITCH = AttributeModel('fk_orient_switch')
    FK_PARENT_SWITCH = AttributeModel('fk_parent_switch')
    IK_PARENT_SWITCH = AttributeModel('ik_parent_switch')
    RIBBON = AttributeModel(
        'ribbon',  attribute_type=MayaAttributeTypes.BOOL,
        tooltip='Add Forward Kinematics to the Limb during build.')
    RIBBON_SECTIONS = AttributeModel(
        'ribbon_sections', attribute_type=MayaAttributeTypes.SHORT,
        tooltip='Amount of follower joints the limb Ribbon should have.')
    ADD_MID_ANIMS = AttributeModel(
        'add_mid_anims',
        tooltip='Whether or not the Ribbon should have extra middle '
                'controllers in between main controllers.')
    # Graph Attributes (2D)
    GRAPH_POSITION = AttributeModel('graph_position')
    GRAPH_OFFSET = AttributeModel('graph_offset')
    GRAPH_SIZE = AttributeModel('graph_size')
    GRAPH_DIRECTION = AttributeModel('graph_direction')
    DIRECTION = AttributeModel('direction')
    UP_DIRECTION = AttributeModel('up_direction')
    OFFSET = AttributeModel('offset')
    LENGTH = AttributeModel('length')

    # 3d Attributes
    AIM_VECTOR = AttributeModel('aim_vector')
    UP_VECTOR = AttributeModel('up_vector')

    # String attributes
    SIDE = AttributeModel('side')
    COLOR = AttributeModel('color')
    NAMING_CONVENTION_NAME = AttributeModel('naming_convention_name')
    # CONTROLLERS = AttributeModel('controllers')

    TIP_JOINT = AttributeModel('tip_joint')
    SYSTEM_NODES_MIRROR = AttributeModel('system_nodes_mirror')  # check if still needed
    # CONTROLLERS_MIRROR = AttributeModel('controllers_mirror')  # check if still needed

    # Asset Structure Attributes
    FOLLOWERS = AttributeModel('followers')
    FOLLOWER_PLUG = AttributeModel('follower_plug')

    # Limb Builder Attributes
    GLOBAL_GROUPS = AttributeModel('global_groups')
    LIMB_PART_LABEL = AttributeModel('limb_part_label')
    LIMB_PART_TYPE = AttributeModel('limb_part_type')
    SYSTEM_GRP = AttributeModel('system_grp')
    SYSTEM_NODES = AttributeModel('system_nodes')

    # Guides Attributes
    GUIDES_GRP = AttributeModel('guides_grp')
    GUIDES = AttributeModel('guides')
    BASE_GUIDE = AttributeModel('base_guide')
    SPLIT_GUIDES = AttributeModel('split_guides')
    TIP_GUIDE = AttributeModel('tip_guide')
    UP_GUIDE = AttributeModel('up_guide')
    BASE_GUIDE_JOINT = AttributeModel('base_guide_joint')
    GUIDE_HELPERS_GRP = AttributeModel('guide_helpers_grp')
    GUIDE_JOINTS_GRP = AttributeModel('guide_joints_grp')
    GUIDE_JOINTS = AttributeModel('guide_joints')
    GUIDE_SYSTEM_NODES = AttributeModel('guide_system_nodes')
    GUIDES_MEMORY = AttributeModel('guides_memory')
    FOLLOWER_GUIDES = AttributeModel('follower_guides')

    # Skin Attributes
    SKIN_JOINTS = AttributeModel('skin_joints')
    SKIN_JOINTS_MIRROR = AttributeModel('skin_joints_mirror')  # check if still needed
    RIBBON_LEADER_SKIN_JOINTS = AttributeModel('ribbon_leader_skin_joints')
    RIBBON_FOLLOWER_SKIN_JOINTS = AttributeModel('ribbon_follower_skin_joints')

    # Fk Attributes
    ADD_FK = AttributeModel(
        'add_fk', tooltip='Add Forward Kinematics to the Limb during build.')
    FK = AttributeModel('fk')
    FK_JOINTS = AttributeModel('fk_joints')
    FK_ANIMS = AttributeModel('fk_anims')
    FK_MIRROR = AttributeModel('fk_mirror')  # check if still needed
    # CONTROLLERS_MIRROR_FK = AttributeModel('controllers_FK_mirror')  # check if still needed

    # Ik Attributes
    ADD_IK = AttributeModel(
        'add_ik', tooltip='Add Inverse Kinematics to the Limb during build.')
    IK = AttributeModel('ik')
    IK_JOINTS = AttributeModel('ik_joints')
    IK_ANIMS = AttributeModel('ik_anims')
    IK_HANDLES = AttributeModel('ik_handles')
    IK_HANDLE_NULL = AttributeModel('ik_handle_null')
    IK_ROOT_NULL = AttributeModel('ik_root_null')
    IK_OFFSET_NULL = AttributeModel('ik_offset_null')
    IK_ANIM_GRP = AttributeModel('ik_anim_grp')
    IK_BASE_ANIM = AttributeModel('ik_base_anim')
    IK_OFFSET_ANIM = AttributeModel('ik_offset_anim')
    IK_PV_ANIM = AttributeModel('ik_pv_anim')
    IK_TIP_ANIM = AttributeModel('ik_tip_anim')
    FOOT_REVERSE_IK_ANIM = AttributeModel('foot_reverse_ik_anim')
    FOOT_REVERSE_IK_ANIM_OFFSET = AttributeModel('foot_reverse_ik_anim_offset')
    IK_JOINTS_MIRROR = AttributeModel('ik_joints_mirror')  # check if still needed
    IK_MIRROR = AttributeModel('ik_mirror')  # check if still needed
    IK_SNAP = AttributeModel('ik_snap')  # check if still needed
    SWITCH_ANIM = AttributeModel('switch_anim')
    # IK_SNAP_MIRROR = AttributeModel('ik_snap_mirror'  # check if still needed
    # CONTROLLERS_MIRROR_IK = AttributeModel('controllers_IK_mirror'

    # Reverse Foot Attributes
    ROLL = AttributeModel('roll')
    ROLL_BREAK_ANGLE = AttributeModel('roll_break_angle')
    ROLL_BREAK_DECREASE_LIMIT = AttributeModel('roll_break_decrease_limit')
    TOES_FLEX = AttributeModel('toes_flex')
    TOES_TWIST = AttributeModel('toes_twist')
    TIP_FLEX = AttributeModel('tip_flex')
    TIP_SWING = AttributeModel('tip_swing')
    FOOT_FLEX = AttributeModel('foot_flex')
    HEEL_SWING = AttributeModel('heel_swing')
    BANK = AttributeModel('bank')

    # Ik-Fk Switch Attributes
    CHILDREN_ANIMS_ANCHOR = AttributeModel('children_anims_anchor')

    # Ik Stretch Attributes
    STRETCH_AMOUNT = AttributeModel('stretch_amount')
    PIN_AMOUNT = AttributeModel('pin_amount')
    LENGTH1_OFFSET = AttributeModel('length1_offset')
    LENGTH2_OFFSET = AttributeModel('length2_offset')

    # Eye Attributes
    DEFINITION = AttributeModel('definition')

    # Ribbon Attributes
    RIBBON_LEADER_ANIM_NULLS = AttributeModel('ribbon_leader_anim_nulls')
    RIBBON_LEADER_ANIMS = AttributeModel('ribbon_leader_anims')
    RIBBON_FOLLOWER_ANIMS = AttributeModel('ribbon_follower_anims')

    RIBBON_LEADERS_DISPLAY = AttributeModel('ribbon_leaders_display')
    RIBBON_FOLLOWERS_DISPLAY = AttributeModel('ribbon_followers_display')

    # Anim Sets
    ALL_ANIM_SET = AttributeModel('all_anim_set')
    LIMB_ANIM_SET = AttributeModel('limb_anim_set')
    ANIM_SETS = AttributeModel('anim_sets')

    # ----------------------------------------------------------------------
    # Attribute Types
    BOOL_ATTRIBUTES = (AUTO_FOLLOW, AUTO_MIRROR, ADD_FK, ADD_IK,
                       FK_ORIENT_SWITCH, FK_PARENT_SWITCH, IK_PARENT_SWITCH, RIBBON)
    SHORT_ATTRIBUTES = (GLOBAL_INDEX, INCREMENT, LIMB_SIDES, SEGMENTS,
                        RIBBON_SECTIONS, ADD_MID_ANIMS)
    SHORT3_ATTRIBUTES = (AIM_VECTOR, UP_VECTOR)
    DOUBLE_ATTRIBUTES = (LENGTH,
                         # FK, IK,
                         )
    DOUBLE2_ATTRIBUTES = (GRAPH_POSITION,
                          GRAPH_OFFSET,
                          GRAPH_SIZE,
                          GRAPH_DIRECTION)
    DOUBLE3_ATTRIBUTES = (DIRECTION, UP_DIRECTION)
    MULTI_ATTRIBUTES = (GUIDES,
                        GUIDE_JOINTS,
                        GUIDE_SYSTEM_NODES,
                        SKIN_JOINTS,
                        SYSTEM_NODES)
    STRING_ATTRIBUTES = (COLOR, NAMING_CONVENTION_NAME)

    # Attributes that should be protected from deletion during delete_attr
    DELETABLE_ATTRIBUTES = (FK,
                            IK,
                            RIBBON_LEADERS_DISPLAY,
                            RIBBON_FOLLOWERS_DISPLAY)

    # Attribute Lists
    SYSTEM_SETTINGS = (INCREMENT,
                       GRAPH_POSITION,
                       GRAPH_OFFSET,
                       LENGTH,
                       DIRECTION,
                       UP_DIRECTION)

    USER_SETTINGS = (SIDE,
                     SEGMENTS,
                     AUTO_FOLLOW,
                     AUTO_MIRROR,
                     ADD_FK,
                     ADD_IK,
                     FK_ORIENT_SWITCH,
                     FK_PARENT_SWITCH,
                     IK_PARENT_SWITCH,
                     RIBBON,
                     RIBBON_SECTIONS,
                     ADD_MID_ANIMS,
                     AIM_VECTOR,
                     UP_VECTOR,
                     GRAPH_DIRECTION)
    ALL_ANIMS = (FK_ANIMS, IK_ANIMS, RIBBON_LEADER_ANIMS, RIBBON_FOLLOWER_ANIMS)

    SYMMETRIC_ATTRIBUTES = (GRAPH_DIRECTION, GRAPH_POSITION, DIRECTION)
    SIGNED_ATTRIBUTES = (AIM_VECTOR, UP_VECTOR)

    LIMB_SETTINGS = tuple(set(SYSTEM_SETTINGS + USER_SETTINGS))

    GUIDES_DELETE_ATTRIBUTES = (GUIDES, GUIDE_JOINTS, GUIDE_SYSTEM_NODES)

    MOD_DELETE_ATTRIBUTES = (SYSTEM_NODES, )

    RIG_DELETE_ATTRIBUTES = (SKIN_JOINTS,
                             RIBBON_LEADER_SKIN_JOINTS,
                             RIBBON_FOLLOWER_SKIN_JOINTS,
                             RIBBON_LEADER_ANIM_NULLS,
                             RIBBON_LEADER_ANIMS,
                             RIBBON_FOLLOWER_ANIMS,
                             IK_SNAP,
                             IK_JOINTS,
                             IK_HANDLES,
                             FK_JOINTS,
                             FK_ANIMS,
                             IK_ANIMS,
                             SYSTEM_NODES,
                             ANIM_SETS,
                             FK,
                             IK,
                             RIBBON_LEADERS_DISPLAY,
                             RIBBON_FOLLOWERS_DISPLAY,
                             'orient_switch',  # TO REMOVE LATER
                             'fk_controllers',  # TO REMOVE LATER
                             )

    STRETCH_ATTRIBUTES = (STRETCH_AMOUNT, PIN_AMOUNT,
                          LENGTH1_OFFSET, LENGTH2_OFFSET)

    TYPES = {RIBBON_SECTIONS: 'short',
             ADD_MID_ANIMS: 'short',
             FK_ORIENT_SWITCH: 'bool',
             FK_PARENT_SWITCH: 'bool',
             IK_PARENT_SWITCH: 'bool',
             GRAPH_DIRECTION: 'double2'}
