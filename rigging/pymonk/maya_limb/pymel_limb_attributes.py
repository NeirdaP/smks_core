class AttributesEnum:
    # Short integer  attributes
    GLOBAL_INDEX = 'global_index'
    INCREMENT = 'increment'
    SEGMENTS = 'segments'
    AUTO_FOLLOW = 'auto_follow'
    AUTO_MIRROR = 'auto_mirror'
    ORIENT_SWITCH = 'orient_switch'
    RIBBON = 'ribbon'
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
    GUIDES = 'guides'
    GUIDES_MEMORY = 'guides_memory'
    GUIDE_SYSTEM_NODES = 'guide_system_nodes'
    GLOBAL_GROUPS = 'global_groups'
    GUIDES_GRP = 'guides_grp'
    GUIDE_JOINTS_GRP = 'guide_joints_grp'
    GUIDE_HELPERS_GRP = 'guide_helpers_grp'
    # CONTROLLERS = 'controllers'
    IK_CONTROLLERS = 'ik_controllers'
    FK_CONTROLLERS = 'fk_controllers'
    GUIDE_JOINTS = 'guide_joints'
    SKIN_JOINTS = 'skin_joints'
    TIP_JOINT = 'tip_joint'
    FK_JOINTS = 'fk_joints'
    IK_JOINTS = 'ik_joints'
    IK_JOINTS_MIRROR = 'ik_joints_mirror'
    SYSTEM_NODES = 'system_nodes'

    SYSTEM_GRP = 'system_grp'
    IK_SNAP = 'ik_snap'
    IK_SNAP_MIRROR = 'ik_snap_mirror'
    IK_HANDLES = 'ik_handles'
    CONTROLLERS_MIRROR = 'controllers_mirror'
    CONTROLLERS_MIRROR_IK = 'controllers_IK_mirror'
    CONTROLLERS_MIRROR_FK = 'controllers_FK_mirror'
    SKIN_JOINTS_MIRROR = 'skin_joints_mirror'
    SYSTEM_NODES_MIRROR = 'system_nodes_mirror'

    ADD_IK = 'add_ik'
    ADD_FK = 'add_fk'

    IK = 'ik'
    FK = 'fk'
    IK_MIRROR = 'ik_mirror'
    FK_MIRROR = 'fk_mirror'

    FOLLOWERS = 'followers'
    FOLLOWER_GUIDES = 'follower_guides'

    LIMB_PART_LABEL = 'limb_part_label'
    LIMB_PART_TYPE = 'limb_part_type'
    FOLLOWER_PLUG = 'follower_plug'
    CHILDREN_CONTROLLERS_ANCHOR = 'children_controllers_anchor'
    FOOT_IK_ANIM = 'foot_ik_anim'

    DEFINITION = 'definition'

    SYSTEM_SETTINGS = (
        INCREMENT,
        GRAPH_POSITION,
        GRAPH_OFFSET,
        LENGTH,
        DIRECTION,
        UP_DIRECTION)

    USER_SETTINGS = (
        SIDE,
        SEGMENTS,
        AUTO_FOLLOW,
        AUTO_MIRROR,
        ADD_FK,
        ADD_IK,
        ORIENT_SWITCH,
        RIBBON,
        AIM_VECTOR,
        UP_VECTOR,
    )
    ALL_CONTROLLERS = (FK_CONTROLLERS, IK_CONTROLLERS)

    LIMB_SETTINGS = tuple(set(SYSTEM_SETTINGS + USER_SETTINGS))

    GUIDES_DELETE_ATTRIBUTES = (
        GUIDES,
        GUIDE_JOINTS,
        GUIDE_SYSTEM_NODES,
    )

    MOD_DELETE_ATTRIBUTES = (
        SYSTEM_NODES,
    )

    RIG_DELETE_ATTRIBUTES = (
        SKIN_JOINTS,
        IK_SNAP,
        IK_JOINTS,
        IK_HANDLES,
        FK_JOINTS,
        FK_CONTROLLERS,
        IK_CONTROLLERS,
        SYSTEM_NODES,
    )
