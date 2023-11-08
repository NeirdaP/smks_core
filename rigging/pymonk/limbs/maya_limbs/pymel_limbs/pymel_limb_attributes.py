from smks_core.utils.maya.attributes.attribute_types import MayaAttributeTypes
from .attribute_model import AttributeModel
from .typed_attributes import BoolAttr, ShortAttr, Double2Attr, Double3Attr, \
    DoubleAttr, Short3Attr, MultiAttr, StringAttr, Short2Attr


class AttributesEnum:

    #  __   __   __               ___ ___  __
    # |__) /  \ /  \ |        /\   |   |  |__)
    # |__) \__/ \__/ |___    /~~\  |   |  |  \
    #
    AUTO_FOLLOW = BoolAttr('auto_follow')
    AUTO_MIRROR = BoolAttr('auto_mirror')
    ADD_FK = BoolAttr('add_fk', tooltip='Add Forward Kinematics to the Limb '
                                        'during build.')
    ADD_IK = BoolAttr('add_fk', tooltip='Add Forward Kinematics to the Limb '
                                        'during build.')
    FK_ORIENT_SWITCH = BoolAttr('fk_orient_switch')
    FK_PARENT_SWITCH = BoolAttr('fk_parent_switch')
    IK_PARENT_SWITCH = BoolAttr('ik_parent_switch')
    ADD_RIBBON = BoolAttr('add_ribbon', tooltip='Add Forward Kinematics to the '
                                                'Limb during build.')

    ADD_IK_SPLINE = BoolAttr('add_ik_spline', tooltip='Add an IkSpline Bend '
                                                      'System to the Limb '
                                                      'during build.')
    ADD_MID_ANIMS = BoolAttr('add_mid_anims',
                             tooltip='Whether or not the Ribbon should have '
                                     'extra middle controllers in between main '
                                     'controllers.')

#  __        __   __  ___         ___ ___  __
# /__` |__| /  \ |__)  |      /\   |   |  |__)
# .__/ |  | \__/ |  \  |     /~~\  |   |  |  \
#
    GLOBAL_INDEX = ShortAttr('global_index')
    INCREMENT = ShortAttr('increment')
    SEGMENTS = ShortAttr('segments',
                         tooltip='Amount of sub-parts the limbs should have.')
    LIMB_SIDES = ShortAttr('limb_sides')
    SECTIONS = ShortAttr('sections', tooltip='Amount of follower joints the '
                                             'limbs Ribbon should have.')

#  __        __   __  ___    ___       __          ___ ___  __
# /__` |__| /  \ |__)  |      |  |  | /  \     /\   |   |  |__)
# .__/ |  | \__/ |  \  |      |  |/\| \__/    /~~\  |   |  |  \
#
    GRAPH_POSITION = Short2Attr('graph_position')
    GRAPH_OFFSET = Short2Attr('graph_offset')
    GRAPH_SIZE = Short2Attr('graph_size')
    GRAPH_DIRECTION = Short2Attr('graph_direction')
    SECONDARY_GRAPH_DIRECTION = Short2Attr('secondary_graph_direction')
#  __   __        __        ___         ___ ___  __
# |  \ /  \ |  | |__) |    |__      /\   |   |  |__)
# |__/ \__/ \__/ |__) |___ |___    /~~\  |   |  |  \
#
    LENGTH = DoubleAttr('length')
    RADIUS = DoubleAttr('radius')

#  __   __        __        ___    ___       __          ___ ___  __
# |  \ /  \ |  | |__) |    |__      |  |  | /  \     /\   |   |  |__)
# |__/ \__/ \__/ |__) |___ |___     |  |/\| \__/    /~~\  |   |  |  \
#


#  __   __        __        ___    ___       __   ___  ___         ___ ___  __
# |  \ /  \ |  | |__) |    |__      |  |__| |__) |__  |__      /\   |   |  |__)
# |__/ \__/ \__/ |__) |___ |___     |  |  | |  \ |___ |___    /~~\  |   |  |  \
#
    DIRECTION = Double3Attr('direction')
    UP_DIRECTION = Double3Attr('up_direction')

#  __        __   __  ___    ___       __   ___  ___         ___ ___  __
# /__` |__| /  \ |__)  |      |  |__| |__) |__  |__      /\   |   |  |__)
# .__/ |  | \__/ |  \  |      |  |  | |  \ |___ |___    /~~\  |   |  |  \
#
    # OFFSET = AttributeModel('offset')
    # 3d Attributes
    AIM_VECTOR = Short3Attr('aim_vector')
    UP_VECTOR = Short3Attr('up_vector')

#  __  ___  __          __          ___ ___  __
# /__`  |  |__) | |\ | / _`     /\   |   |  |__)
# .__/  |  |  \ | | \| \__>    /~~\  |   |  |  \
#
    # String attributes
    SIDE = StringAttr('side')
    COLOR = StringAttr('color')
    ASSET_NAME = StringAttr('asset_name')

    BACKGROUND_PATH = StringAttr('background_path')
    BACKGROUND_POS = Short2Attr('background_pos')
    BACKGROUND_SCALE = DoubleAttr('background_scale', min_value=0.1)

    NAMING_CONVENTION_NAME = StringAttr('naming_convention_name')
    # CONTROLLERS = AttributeModel('controllers')

    TIP_JOINT = BoolAttr('tip_joint')
    SYSTEM_NODES_MIRROR = AttributeModel('system_nodes_mirror')  # check if still needed
    # CONTROLLERS_MIRROR = AttributeModel('controllers_mirror')  # check if still needed

    # Asset Structure Attributes
    FOLLOWERS = MultiAttr('followers')
    FOLLOWER_PLUG = BoolAttr('follower_plug')

    # Limb Builder Attributes
    LIMB_PART_LABEL = BoolAttr('limb_part_label')
    LIMB_PART_TYPE = BoolAttr('limb_part_type')
    SYSTEM_GRP = BoolAttr('system_grp')
    GLOBAL_GROUPS = MultiAttr('global_groups')
    SYSTEM_NODES = MultiAttr('system_nodes')

    # Guides Attributes
    GUIDES_GRP = BoolAttr('guides_grp')
    BASE_GUIDE = BoolAttr('base_guide')
    TIP_GUIDE = BoolAttr('tip_guide')
    UP_GUIDE = BoolAttr('up_guide')
    BASE_GUIDE_JOINT = BoolAttr('base_guide_joint')
    GUIDE_HELPERS_GRP = BoolAttr('guide_helpers_grp')
    GUIDE_JOINTS_GRP = BoolAttr('guide_joints_grp')

    SPLIT_GUIDES = MultiAttr('split_guides')
    GUIDES = MultiAttr('guides')
    GUIDE_JOINTS = MultiAttr('guide_joints')
    GUIDE_SYSTEM_NODES = MultiAttr('guide_system_nodes')
    GUIDES_MEMORY = MultiAttr('guides_memory')
    FOLLOWER_GUIDES = MultiAttr('follower_guides')
    BEND_SYSTEM_GROUPS = MultiAttr('bend_system_groups')

    # Ik Spline

    # Skin Attributes
    SKIN_JOINTS = MultiAttr('skin_joints')
    LEADER_SKIN_JOINTS = MultiAttr('leader_skin_joints')
    FOLLOWER_SKIN_JOINTS = MultiAttr('follower_skin_joints')
    SKIN_JOINTS_MIRROR = AttributeModel('skin_joints_mirror')  # check if still needed

    # Fk Attributes
    FK = AttributeModel('fk')
    FK_JOINTS = MultiAttr('fk_joints')
    FK_ANIMS = AttributeModel('fk_anims')
    FK_MIRROR = AttributeModel('fk_mirror')  # check if still needed

    RIBBON = AttributeModel('ribbon')
    IK_SPLINE = AttributeModel('ik_spline')
    LEADER = AttributeModel('leader')
    FOLLOWER = AttributeModel('follower')
    # CONTROLLERS_MIRROR_FK = AttributeModel('controllers_FK_mirror')  # check if still needed

    # Ik Attributes
    ADD_IK = BoolAttr(
        'add_ik', tooltip='Add Inverse Kinematics to the Limb during build.')
    IK = AttributeModel('ik')
    IK_JOINTS = MultiAttr('ik_joints')
    IK_SPLINE_JOINTS = MultiAttr('ik_spline_joints')
    IK_ANIMS = MultiAttr('ik_anims')
    IK_HANDLES = MultiAttr('ik_handles')
    IK_HANDLE_NULL = BoolAttr('ik_handle_null')
    IK_ROOT_NULL = BoolAttr('ik_root_null')
    IK_OFFSET_NULL = BoolAttr('ik_offset_null')
    IK_ANIM_GRP = BoolAttr('ik_anim_grp')
    IK_BASE_ANIM = BoolAttr('ik_base_anim')
    IK_BASE_SNAP = BoolAttr('ik_base_snap')
    IK_OFFSET_ANIM = BoolAttr('ik_offset_anim')
    IK_PV_ANIM = BoolAttr('ik_pv_anim')
    IK_TIP_ANIM = BoolAttr('ik_tip_anim')
    FOOT_REVERSE_IK_ANIM = BoolAttr('foot_reverse_ik_anim')
    FOOT_REVERSE_IK_ANIM_OFFSET = BoolAttr('foot_reverse_ik_anim_offset')
    IK_JOINTS_MIRROR = AttributeModel('ik_joints_mirror')  # check if still needed
    IK_MIRROR = AttributeModel('ik_mirror')  # check if still needed
    IK_SNAP = AttributeModel('ik_snap')  # check if still needed
    SWITCH_ANIM = AttributeModel('switch_anim')
    FK_PV = AttributeModel('fk_pv')
    # IK_SNAP_MIRROR = AttributeModel('ik_snap_mirror'  # check if still needed
    # CONTROLLERS_MIRROR_IK = AttributeModel('controllers_IK_mirror'

    # Reverse Foot Attributes
    ROLL = DoubleAttr('roll')
    ROLL_OFFSET = DoubleAttr('roll_offset')
    ROLL_BREAK_ANGLE = DoubleAttr('roll_break_angle')
    ROLL_BREAK_DECREASE_LIMIT = DoubleAttr('roll_break_decrease_limit')
    TOES_FLEX = DoubleAttr('toes_flex')
    TOES_TWIST = DoubleAttr('toes_twist')
    TIP_FLEX = DoubleAttr('tip_flex')
    TIP_SWING = DoubleAttr('tip_swing')
    FOOT_FLEX = DoubleAttr('foot_flex')
    HEEL_SWING = DoubleAttr('heel_swing')
    BANK = DoubleAttr('bank')

    # Ik-Fk Switch Attributes
    CHILDREN_ANIMS_ANCHOR = AttributeModel('children_anims_anchor')

    # Ik Stretch Attributes
    STRETCH_AMOUNT = DoubleAttr('stretch_amount', min_value=0.0,
                                max_value=1.0)
    MASS_COMP_AMOUNT = DoubleAttr('mass_comp_amount', min_value=0.0,
                                  max_value=1.0)
    PIN_AMOUNT = DoubleAttr('pin_amount', min_value=0.0, max_value=1.0)
    LENGTH1_OFFSET = DoubleAttr('length1_offset', min_value=-0.99)
    LENGTH2_OFFSET = DoubleAttr('length2_offset', min_value=-0.99)

    # Eye Attributes
    DEFINITION = ShortAttr('definition')
    CARTOON_STYLE = BoolAttr('cartoon_style')
    HERGE_STYLE = BoolAttr('herge_style')

    # Ribbon Attributes
    LEADER_ANIM_NULLS = MultiAttr('leader_anim_nulls')
    LEADER_ANIMS = MultiAttr('leader_anims')
    FOLLOWER_ANIMS = MultiAttr('follower_anims')

    LEADERS_DISPLAY = BoolAttr('leaders_display')
    FOLLOWERS_DISPLAY = BoolAttr('followers_display')

    # Anim Sets
    ALL_ANIM_SET = BoolAttr('all_anim_set')
    LIMB_ANIM_SET = BoolAttr('limb_anim_set')
    ANIM_SETS = MultiAttr('anim_sets')

    # ----------------------------------------------------------------------
    # Attribute Types
    CREATION_ATTRIBUTES = (GLOBAL_INDEX,
                           INCREMENT,
                           LIMB_SIDES,
                           SEGMENTS,
                           SECTIONS,
                           ADD_MID_ANIMS,
                           AUTO_FOLLOW,
                           AUTO_MIRROR,
                           ADD_FK,
                           ADD_IK,
                           FK_ORIENT_SWITCH,
                           FK_PARENT_SWITCH,
                           IK_PARENT_SWITCH,
                           ADD_RIBBON,
                           COLOR,
                           NAMING_CONVENTION_NAME,
                           GRAPH_POSITION,
                           GRAPH_OFFSET,
                           GRAPH_SIZE,
                           GRAPH_DIRECTION,
                           SECONDARY_GRAPH_DIRECTION,
                           AIM_VECTOR,
                           UP_VECTOR,
                           LENGTH,
                           DIRECTION,
                           UP_DIRECTION,
                           GUIDES,
                           GUIDE_JOINTS,
                           GUIDE_SYSTEM_NODES,
                           SKIN_JOINTS,
                           SYSTEM_NODES)

    # Attributes that should be protected from deletion during delete_attr
    DELETABLE_ATTRIBUTES = (FK, IK, LEADERS_DISPLAY, FOLLOWERS_DISPLAY)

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
                     ADD_RIBBON,
                     SECTIONS,
                     ADD_MID_ANIMS,
                     AIM_VECTOR,
                     UP_VECTOR,
                     GRAPH_DIRECTION,
                     SECONDARY_GRAPH_DIRECTION)
    EYE_USER_SETTINGS = (CARTOON_STYLE, HERGE_STYLE)
    ALL_ANIMS = (FK_ANIMS, IK_ANIMS, LEADER_ANIMS, FOLLOWER_ANIMS)

    SYMMETRIC_ATTRIBUTES = (GRAPH_DIRECTION, SECONDARY_GRAPH_DIRECTION,
                            GRAPH_POSITION, GRAPH_OFFSET, DIRECTION)
    SIGNED_ATTRIBUTES = (AIM_VECTOR, UP_VECTOR)

    LIMB_SETTINGS = tuple(set(SYSTEM_SETTINGS + USER_SETTINGS))

    # GUIDES_DELETE_ATTRIBUTES = (GUIDES, GUIDE_JOINTS, GUIDE_SYSTEM_NODES)

    # MOD_DELETE_ATTRIBUTES = (SYSTEM_NODES, )

    # RIG_DELETE_ATTRIBUTES = (SKIN_JOINTS,
    #                          LEADER_SKIN_JOINTS,
    #                          FOLLOWER_SKIN_JOINTS,
    #                          LEADER_ANIM_NULLS,
    #                          LEADER_ANIMS,
    #                          FOLLOWER_ANIMS,
    #                          BEND_SYSTEM_GROUPS,
    #                          IK_SNAP,
    #                          IK_JOINTS,
    #                          IK_HANDLES,
    #                          FK_JOINTS,
    #                          FK_ANIMS,
    #                          IK_ANIMS,
    #                          SYSTEM_NODES,
    #                          ANIM_SETS,
    #                          FK,
    #                          IK,
    #                          LEADERS_DISPLAY,
    #                          FOLLOWERS_DISPLAY,
    #                          )

    STRETCH_ATTRIBUTES = (STRETCH_AMOUNT, MASS_COMP_AMOUNT, PIN_AMOUNT,
                          LENGTH1_OFFSET, LENGTH2_OFFSET)
