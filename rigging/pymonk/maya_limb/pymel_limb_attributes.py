class AttributesEnum:
    # Short integer  attributes
    GLOBAL_INDEX = 'global_index'
    INCREMENT = 'increment'
    SEGMENTS = 'segments'
    LIMB_SIDES = 'limb_sides'
    AUTO_FOLLOW = 'auto_follow'
    AUTO_MIRROR = 'auto_mirror'
    FK_ORIENT_SWITCH = 'fk_orient_switch'
    FK_PARENT_SWITCH = 'fk_parent_switch'
    IK_PARENT_SWITCH = 'ik_parent_switch'
    RIBBON = 'ribbon'
    RIBBON_SECTIONS = 'ribbon_sections'
    ADD_MID_ANIMS = 'add_mid_anims'
    # Graph Attributes (2D)
    GRAPH_POSITION = 'graph_position'
    GRAPH_OFFSET = 'graph_offset'
    GRAPH_SIZE = 'graph_size'
    GRAPH_DIRECTION = 'graph_direction'
    DIRECTION = 'direction'
    UP_DIRECTION = 'up_direction'
    OFFSET = 'offset'
    LENGTH = 'length'

    # 3d Attributes
    AIM_VECTOR = 'aim_vector'
    UP_VECTOR = 'up_vector'

    # String attributes
    SIDE = 'side'
    COLOR = 'color'
    NAMING_CONVENTION_NAME = 'naming_convention_name'
    # CONTROLLERS = 'controllers'

    TIP_JOINT = 'tip_joint'
    SYSTEM_NODES_MIRROR = 'system_nodes_mirror'  # check if still needed
    # CONTROLLERS_MIRROR = 'controllers_mirror'  # check if still needed

    # Asset Structure Attributes
    FOLLOWERS = 'followers'
    FOLLOWER_PLUG = 'follower_plug'

    # Limb Builder Attributes
    GLOBAL_GROUPS = 'global_groups'
    LIMB_PART_LABEL = 'limb_part_label'
    LIMB_PART_TYPE = 'limb_part_type'
    SYSTEM_GRP = 'system_grp'
    SYSTEM_NODES = 'system_nodes'

    # Guides Attributes
    GUIDES_GRP = 'guides_grp'
    GUIDES = 'guides'
    BASE_GUIDE = 'base_guide'
    SPLIT_GUIDES = 'split_guides'
    TIP_GUIDE = 'tip_guide'
    UP_GUIDE = 'up_guide'
    BASE_GUIDE_JOINT = 'base_guide_joint'
    GUIDE_HELPERS_GRP = 'guide_helpers_grp'
    GUIDE_JOINTS_GRP = 'guide_joints_grp'
    GUIDE_JOINTS = 'guide_joints'
    GUIDE_SYSTEM_NODES = 'guide_system_nodes'
    GUIDES_MEMORY = 'guides_memory'
    FOLLOWER_GUIDES = 'follower_guides'

    # Skin Attributes
    SKIN_JOINTS = 'skin_joints'
    SKIN_JOINTS_MIRROR = 'skin_joints_mirror'  # check if still needed
    RIBBON_LEADER_SKIN_JOINTS = 'ribbon_leader_skin_joints'
    RIBBON_FOLLOWER_SKIN_JOINTS = 'ribbon_follower_skin_joints'

    # Fk Attributes
    ADD_FK = 'add_fk'
    FK = 'fk'
    FK_JOINTS = 'fk_joints'
    FK_ANIMS = 'fk_anims'
    FK_MIRROR = 'fk_mirror'  # check if still needed
    # CONTROLLERS_MIRROR_FK = 'controllers_FK_mirror'  # check if still needed

    # Ik Attributes
    ADD_IK = 'add_ik'
    IK = 'ik'
    IK_JOINTS = 'ik_joints'
    IK_ANIMS = 'ik_anims'
    IK_HANDLES = 'ik_handles'
    IK_HANDLE_NULL = 'ik_handle_null'
    IK_ROOT_NULL = 'ik_root_null'
    IK_OFFSET_NULL = 'ik_offset_null'
    IK_ANIM_GRP = 'ik_anim_grp'
    IK_BASE_ANIM = 'ik_base_anim'
    IK_OFFSET_ANIM = 'ik_offset_anim'
    IK_PV_ANIM = 'ik_pv_anim'
    IK_TIP_ANIM = 'ik_tip_anim'
    FOOT_REVERSE_IK_ANIM = 'foot_reverse_ik_anim'
    FOOT_REVERSE_IK_ANIM_OFFSET = 'foot_reverse_ik_anim_offset'
    IK_JOINTS_MIRROR = 'ik_joints_mirror'  # check if still needed
    IK_MIRROR = 'ik_mirror'  # check if still needed
    IK_SNAP = 'ik_snap'  # check if still needed
    SWITCH_ANIM = 'switch_anim'
    # IK_SNAP_MIRROR = 'ik_snap_mirror'  # check if still needed
    # CONTROLLERS_MIRROR_IK = 'controllers_IK_mirror'

    # Reverse Foot Attributes
    ROLL = 'roll'
    ROLL_BREAK_ANGLE = 'roll_break_angle'
    ROLL_BREAK_DECREASE_LIMIT = 'roll_break_decrease_limit'
    TOES_FLEX = 'toes_flex'
    TOES_TWIST = 'toes_twist'
    TIP_FLEX = 'tip_flex'
    TIP_SWING = 'tip_swing'
    FOOT_FLEX = 'foot_flex'
    HEEL_SWING = 'heel_swing'
    BANK = 'bank'

    # Ik-Fk Switch Attributes
    CHILDREN_ANIMS_ANCHOR = 'children_anims_anchor'

    # Ik Stretch Attributes
    STRETCH_AMOUNT = 'stretch_amount'
    PIN_AMOUNT = 'pin_amount'
    LENGTH1_OFFSET = 'length1_offset'
    LENGTH2_OFFSET = 'length2_offset'

    # Eye Attributes
    DEFINITION = 'definition'

    # Ribbon Attributes
    RIBBON_LEADER_ANIM_NULLS = 'ribbon_leader_anim_nulls'
    RIBBON_LEADER_ANIMS = 'ribbon_leader_anims'
    RIBBON_FOLLOWER_ANIMS = 'ribbon_follower_anims'

    RIBBON_LEADERS_DISPLAY = 'ribbon_leaders_display'
    RIBBON_FOLLOWERS_DISPLAY = 'ribbon_followers_display'

    # Anim Sets
    ALL_ANIM_SET = 'all_anim_set'
    LIMB_ANIM_SET = 'limb_anim_set'
    ANIM_SETS = 'anim_sets'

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
