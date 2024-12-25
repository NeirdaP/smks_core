from smks_core.maya.nodes.attributes.attribute_types import (BoolAttr,
                                                             EnumAttr,
                                                             ShortAttr,
                                                             Short2Attr,
                                                             DoubleAttr,
                                                             Double3Attr,
                                                             Short3Attr,
                                                             StringAttr,
                                                             MultiAttr)


class LimbAttribute:

    #  __   __   __               ___ ___  __
    # |__) /  \ /  \ |        /\   |   |  |__)
    # |__) \__/ \__/ |___    /~~\  |   |  |  \
    #
    AUTO_FOLLOW = BoolAttr('auto_follow')
    AUTO_MIRROR = BoolAttr('auto_mirror')
    FK_ORIENT_SWITCH = BoolAttr('fk_orient_switch')
    FK_PARENT_SWITCH = BoolAttr('fk_parent_switch')
    IK_PARENT_SWITCH = BoolAttr('ik_parent_switch')
    OFFSET_VISIBILITY = BoolAttr('offset_visibility', keyable=True)
    GEOMETRY_VISIBILITY = BoolAttr('geometry_visibility', dv=True,
                                   keyable=True)
    GEOMETRY_VISIBILITY_ENUM = EnumAttr('geometry_visibility',
                                        keyable=True)
    ADD_RIBBON = BoolAttr('add_ribbon',
                          tooltip='Add Forward Kinematics to the Limb during '
                                  'build.')

    ADD_IK_SPLINE = BoolAttr('add_ik_spline',
                             tooltip='Add an IkSpline Bend System to the Limb '
                                     'during build.')
    ADD_MID_ANIMS = BoolAttr('add_mid_anims',
                             tooltip='Whether or not the Ribbon should have '
                                     'extra middle controllers in between main '
                                     'controllers.')
    FINGERS_ANIM = BoolAttr('fingers_anim')

#  __        __   __  ___         ___ ___  __
# /__` |__| /  \ |__)  |      /\   |   |  |__)
# .__/ |  | \__/ |  \  |     /~~\  |   |  |  \
#
    GLOBAL_INDEX = ShortAttr('global_index')
    INCREMENT = ShortAttr('increment')
    SEGMENTS = ShortAttr('segments',
                         tooltip='Amount of sub-parts the limbs should have.')
    TYPE = ShortAttr('type')
    LIMB_SIDES = ShortAttr('limb_sides')
    SECTIONS = ShortAttr('sections', tooltip='Amount of follower joints the '
                                             'limbs Ribbon should have.')
    RIG_MODE = ShortAttr('rig_mode', min_value=0, max_value=1, keyable=True)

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
    CURRENT_LENGTH = DoubleAttr('current_length', keyable=True, min_value=0)
    RADIUS = DoubleAttr('radius')
    SPREAD = DoubleAttr('spread', keyable=True, min_value=0, max_value=10)
    SPREAD_MIN = DoubleAttr('spread_min', keyable=True, dv=0)
    SPREAD_MAX = DoubleAttr('spread_max', keyable=True, dv=15)
    SPREAD_FACTOR = DoubleAttr('spread_factor', keyable=True,
                               min_value=-1, max_value=1, dv=1)
    CUP_FACTOR = DoubleAttr('cup_factor', keyable=True,
                               min_value=-1, max_value=1, dv=1)
    CURL = DoubleAttr('curl', keyable=True, min_value=0, max_value=10)
    CURL_MIN = DoubleAttr('curl_min', keyable=True, dv=0)
    CURL_MAX = DoubleAttr('curl_max', keyable=True, dv=45)
    CURL_LIMIT = DoubleAttr('curl_limit', keyable=True,
                               min_value=-180, max_value=180, dv=45)
    CUP = DoubleAttr('cup', keyable=True, min_value=0, max_value=10)
    CUP_MIN = DoubleAttr('cup_min', keyable=True, dv=0)
    CUP_MAX = DoubleAttr('cup_max', keyable=True, dv=15)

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
    OTHER_TYPE = StringAttr('otherType')  # Maya defined
    BUILD_TYPE = StringAttr('build_type')
    SIDE = StringAttr('side')
    COLOR = StringAttr('color')
    ASSET_NAME = StringAttr('asset_name')

    BACKGROUND_PATH = StringAttr('background_path')
    BACKGROUND_POS = Short2Attr('background_pos')
    BACKGROUND_SCALE = DoubleAttr('background_scale',
                                  min_value=0.1)

    NAMING_CONVENTION_NAME = StringAttr('naming_convention_name')
    # CONTROLLERS = AttributeModel('controllers')

    GUIDE_BUILDER_NAMES = StringAttr('guide_builder_names')
    MOD_BUILDER_NAMES = StringAttr('mod_builder_names')
    RIG_BUILDER_NAMES = StringAttr('rig_builder_names')
    POST_RIG_BUILDER_NAMES = StringAttr('post_rig_builder_names')

    # -------------------------------------------------------------------------
    TIP_JOINT = BoolAttr('tip_joint')
    # SYSTEM_NODES_MIRROR = ModelAttribute('system_nodes_mirror')  # check if still needed
    # CONTROLLERS_MIRROR = AttributeModel('controllers_mirror')  # check if still needed

    # Asset Structure Attributes
    FOLLOWERS = MultiAttr('followers')
    FOLLOWER_PLUG = BoolAttr('follower_plug')

    # Limb Builder Attributes
    LIMB_PART_LABEL = BoolAttr('limb_part_label')
    LIMB_PART_TYPE = BoolAttr('limb_part_type')

    RIG_ROOT_GRP = BoolAttr('rig_root_grp')
    MSH_GRP = BoolAttr('msh_grp')
    LIMBS_GRP = BoolAttr('limbs_grp')
    SYSTEM_GRP = BoolAttr('system_grp')

    LIMB_GEOMETRIES = MultiAttr('limb_geometries', keyable=False)
    CONNECTED_NULLS = MultiAttr('connected_nulls')

    PROTECTED_ELEMENTS = MultiAttr('protected_elements',
                                   keyable=False,
                                   tooltip='Elements which should never be '
                                           'deleted when deleting guides or '
                                           'rig.')
    GLOBAL_GROUPS = MultiAttr('global_groups')
    GLOBAL_GUIDE_GRPS = MultiAttr('global_guide_grps')
    GLOBAL_MOD_GRPS = MultiAttr('global_mod_grps')
    SYSTEM_NODES = MultiAttr('system_nodes')

    # Guides Attributes
    GUIDES_GRP = BoolAttr('guides_grp')
    BASE_GUIDE = BoolAttr('base_guide')
    TIP_GUIDE = BoolAttr('tip_guide')
    UP_GUIDE = BoolAttr('up_guide')
    BASE_GUIDE_JOINT = BoolAttr('base_guide_joint')
    GUIDE_HELPERS_GRP = BoolAttr('guide_helpers_grp')
    GUIDE_JOINTS_GRP = BoolAttr('guide_joints_grp')
    GUIDE_LOCKS_GRP = BoolAttr('guide_locks_grp')

    SPLIT_GUIDES = MultiAttr('split_guides')
    # SPLIT_GUIDE_JOINTS = MultiAttr('split_guide_joints')
    GUIDES = MultiAttr('guides')
    GUIDE_JOINTS = MultiAttr('guide_joints')
    GUIDE_SYSTEM_NODES = MultiAttr('guide_system_nodes')
    GUIDES_MEMORY = MultiAttr('guides_memory')
    FOLLOWER_GUIDES = MultiAttr('follower_guides')
    BEND_SYSTEM_GROUPS = MultiAttr('bend_system_groups')
    ROUNDNESS = DoubleAttr('roundness', min_value=0, max_value=2, dv=0,
                           keyable=True)
    TENSION = DoubleAttr('tension', keyable=True)
    REVERSED_TENSION = DoubleAttr('reversed_tension', keyable=True)
    ROUNDNESS_ANIM = BoolAttr('roundness_anim')

    ORIENT_BLEND = DoubleAttr('orient_blend', min_value=0, max_value=1, dv=0.5,
                              keyable=True)
    OPTIONAL_MASS_COMP_NODE = BoolAttr('optional_mass_comp_node')

    # Ik Spline

    # Skin Attributes
    SKIN_GRP = BoolAttr('skin_grp')

    SKIN_JOINTS = MultiAttr('skin_joints')
    BLEND_SKIN_JOINTS = MultiAttr('blend_skin_joints')
    LEADER_SKIN_JOINTS = MultiAttr('leader_skin_joints')
    FOLLOWER_SKIN_JOINTS = MultiAttr('follower_skin_joints')
    # SKIN_JOINTS_MIRROR = ModelAttribute('skin_joints_mirror')  # check if still needed

    ANIM_GRP = BoolAttr('anim_grp')

    GLOBAL_SCALE_NULL = BoolAttr('global_scale_null')
    SKIN_GLOBAL_SCALE_NULL = BoolAttr('skin_global_scale_null')

    # Fk Attributes
    ADD_FK = BoolAttr('add_fk',
                      tooltip='Add Forward Kinematics to the Limb during build.')
    IS_FK_CHAIN = BoolAttr('is_fk_chain',
                           tooltip='Declare this limb as an Fk Chain. Allows '
                                   'you to control the entire chain from a '
                                   'super controller at the tip of the chain '
                                   '(good for tongue, laces, hair, tails, '
                                   'etc...).')
    FK = DoubleAttr('fk', min_value=0, max_value=1, keyable=False)
    FK_JOINTS = MultiAttr('fk_joints')
    FK_ANIMS = MultiAttr('fk_anims')

    FK_ANIM_NULLS = MultiAttr('fk_anim_nulls')
    # FK_MIRROR = ModelAttribute('fk_mirror')  # check if still needed
    FK_ANIM_GRP = BoolAttr('fk_anim_grp')
    FK_CHAIN_ANIM = BoolAttr('fk_chain_anim')
    FK_CHAIN_CONNECTED_ANIM_NULLS = MultiAttr('fk_chain_anim_connected_nulls')
    FK_CHAIN_CONNECTED_SKIN_NULLS = MultiAttr('fk_chain_connected_skin_nulls')

    RIBBON = BoolAttr('ribbon')
    IK_SPLINE = BoolAttr('ik_spline')
    LEADER = BoolAttr('leader')
    FOLLOWER = BoolAttr('follower')
    # CONTROLLERS_MIRROR_FK = AttributeModel('controllers_FK_mirror')  # check if still needed

    # Ik Attributes
    ADD_IK = BoolAttr('add_ik',
                      tooltip='Add Inverse Kinematics to the Limb during build.')
    IK = DoubleAttr('ik',
                    min_value=0,
                    max_value=1,
                    keyable=True)
    BEND_EXTREME = DoubleAttr('bend_extreme')
    BEND = DoubleAttr('bend')
    MICRO = DoubleAttr('micro')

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
    # IK_JOINTS_MIRROR = ModelAttribute('ik_joints_mirror')  # check if still needed
    # IK_MIRROR = ModelAttribute('ik_mirror')  # check if still needed
    SWITCH_ANIM = BoolAttr('switch_anim')
    FK_PV = BoolAttr('fk_pv')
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

    GEOMETRIES_VISIBILITY_SWITCH = BoolAttr('geometries_visibility_switch')

    # Ik-Fk Switch Attributes
    CHILDREN_ANIMS_ANCHOR = BoolAttr('children_anims_anchor')

    # Ik Stretch Attributes
    STRETCH_AMOUNT = DoubleAttr('stretch_amount',
                                min_value=0.0,
                                max_value=1.0,
                                dv=1,
                                keyable=True)
    MASS_COMP_AMOUNT = DoubleAttr('mass_comp_amount',
                                  min_value=0.0,
                                  max_value=1.0,
                                  dv=0,
                                  keyable=True)
    PIN_AMOUNT = DoubleAttr('pin_amount',
                            min_value=0.0,
                            max_value=1.0,
                            keyable=True)
    LENGTH1_OFFSET = DoubleAttr('length1_offset',
                                min_value=-0.99,
                                keyable=True)
    LENGTH2_OFFSET = DoubleAttr('length2_offset',
                                min_value=-0.99,
                                keyable=True)

    # Eye Attributes
    DEFINITION = ShortAttr('definition',
                           min_value=1,
                           keyable=False)
    EYE_RADIUS = DoubleAttr('eye_radius',
                            min_value=0.01,
                            max_value=None,
                            dv=1.0,
                            keyable=True)
    LOC_SIZE = DoubleAttr('loc_size',
                          min_value=0.01,
                          max_value=None,
                          dv=2)
    CARTOON_STYLE = BoolAttr('cartoon_style')
    HERGE_STYLE = BoolAttr('herge_style')

    REVOLVE_BUILD_CRV_GRP = BoolAttr('revolve_build_crv_grp')
    REVOLVE_SURF_GRP = BoolAttr('revolved_surf_grp')
    LOFT_BUILD_CRV_GRP = BoolAttr('loft_build_crv_grp')
    BUILD_GRP = BoolAttr('build_grp')

    BUILD_CRV_GRP = BoolAttr('build_crv_grp')
    BUILD_SURF_GRP = BoolAttr('build_surf_grp')
    LOFTED_SURF_GRP = BoolAttr('lofted_surf_grp')
    UV_MSH_GRP = BoolAttr('uv_msh_grp')
    EYE_SKIN = BoolAttr('eye_skin')
    FFD = BoolAttr('ffd')

    SYSTEM_MSH_GRP = BoolAttr('system_msh_grp')
    SYSTEM_MSH = BoolAttr('system_msh')
    ANIM_OFFSET_GRP = BoolAttr('anim_offset_grp')
    EYE_PLACEMENT_NULL = BoolAttr('eye_placement_null')
    AIM_ANIM = BoolAttr('aim_anim')

    CORNEA_MSH = BoolAttr('cornea_msh')
    CORNEA_SYSTEM_MSH = BoolAttr('cornea_system_msh')

    EYEBALL_REVOLVE_CRV = BoolAttr('eyeball_revolve_crv')
    EYEBALL_REVOLVE_CRV_NODE = BoolAttr('eyeball_revolve_crv_node')
    EYEBALL_REVOLVE_SURF = BoolAttr('eyeball_revolve_surf')
    EYEBALL_MSH = BoolAttr('eyeball_msh')
    EYEBALL_SYSTEM_MSH = BoolAttr('eyeball_system_msh')
    EYEBALL_RATIO = DoubleAttr('eyeball_ratio')

    PUPIL_RADIUS = DoubleAttr('pupil_radius')
    PUPIL_DEPTH = DoubleAttr('pupil_depth')
    PUPIL_HEIGHT = DoubleAttr('pupil_height')
    PUPIL_WIDTH = DoubleAttr('pupil_width')
    REAL_PUPIL_RADIUS = DoubleAttr('real_pupil_radius')
    PUPIL_REVOLVE_SURF = BoolAttr('pupil_revolve_surf')
    PUPIL_MSH = BoolAttr('pupil_msh')
    PUPIL_SYSTEM_MSH = BoolAttr('pupil_system_msh')


    IRIS_INNER_LOFT_BUILD_CRV = BoolAttr('iris_inner_loft_build_crv')
    IRIS_OUTER_LOFT_BUILD_CRV = BoolAttr('iris_outer_loft_build_crv')
    IRIS_INNER_DEPTH = DoubleAttr('iris_inner_depth')
    IRIS_OUTER_DEPTH = DoubleAttr('iris_outer_depth')
    IRIS_RADIUS_OFFSET = DoubleAttr('iris_radius_offset')
    IRIS_HEIGHT = DoubleAttr('iris_height')
    IRIS_WIDTH = DoubleAttr('iris_width')
    IRIS_FADE = DoubleAttr('iris_fade')
    IRIS_MSH = BoolAttr('iris_msh')
    IRIS_SYSTEM_MSH = BoolAttr('iris_system_msh')

    IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV = BoolAttr(
        'iris_system_outer_loft_build_crv')
    IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV_NODE = BoolAttr(
            'iris_system_outer_loft_build_crv_node')

    SPECULAR_MSH = BoolAttr('specular_msh')
    SPECULAR_SYSTEM_MSH = BoolAttr('specular_system_msh')

    # Abstract Nurbs Attributes
    EYEBALL_LOFT_BUILD_CRVS = MultiAttr('eyeball_loft_build_crvs')
    LEADER_ANIM_NULLS = MultiAttr('leader_anim_nulls')  # deprecated
    LEADER_ANIMS = MultiAttr('leader_anims')  # deprecated

    BEND_ANIM_NULLS = MultiAttr('bend_anim_nulls')
    BEND_EXTREME_ANIM_NULLS = MultiAttr('bend_extreme_anim_nulls')

    BEND_ANIMS = MultiAttr('bend_anims')
    BEND_EXTREME_ANIMS = MultiAttr('bend_extreme_anims')

    BEND_ANIMS_DISPLAY = BoolAttr('bend_anims_display', dv=False)

    MICRO_ANIMS = MultiAttr('micro_anims')
    MICRO_ANIM_NULLS = MultiAttr('micro_anim_nulls')
    MICRO_ANIMS_DISPLAY = BoolAttr('micro_anims_display', dv=False)

    # Ribbon Attributes
    RIBBON_GEOMETRY = BoolAttr('ribbon_geometry')

    # Anim Sets
    ALL_ANIM_SET = BoolAttr('all_anim_set')
    LIMB_ANIM_SET = BoolAttr('limb_anim_set')
    ANIM_SETS = MultiAttr('anim_sets')
    ALL_SKIN_SET = BoolAttr('all_skin_set')

    # Sole Attributes
    IN_ROOT_NULL = BoolAttr('in_root_null')
    OUT_ROOT_NULL = BoolAttr('out_root_null')
    HEEL_ROOT_NULL = BoolAttr('heel_root_null')
    TIP_ROOT_NULL = BoolAttr('tip_root_null')
    IN_OFFSET_NULL = BoolAttr('in_offset_null')
    OUT_OFFSET_NULL = BoolAttr('out_offset_null')
    HEEL_OFFSET_NULL = BoolAttr('heel_offset_null')
    TIP_OFFSET_NULL = BoolAttr('tip_offset_null')

    # ----------------------------------------------------------------------
    # Attributes that are all created when creating a MayaLimbModel.
    # Add to this list, any attribute that should always appear on every
    # newly created MayaLimbModel node.
    CREATION_ATTRIBUTES = (GLOBAL_INDEX,
                           BUILD_TYPE,
                           INCREMENT,
                           LIMB_SIDES,
                           SEGMENTS,
                           SECTIONS,
                           ADD_MID_ANIMS,
                           AUTO_FOLLOW,
                           AUTO_MIRROR,
                           ADD_FK,
                           IS_FK_CHAIN,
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
                           SYSTEM_NODES,
                           # GUIDE_BUILDER_NAMES,
                           # MOD_BUILDER_NAMES,
                           # RIG_BUILDER_NAMES,
                           # POST_RIG_BUILDER_NAMES,
                           GEOMETRIES_VISIBILITY_SWITCH,
                           RIG_MODE)

    # Attribute Lists
    SYSTEM_SETTINGS = (INCREMENT,
                       GRAPH_POSITION,
                       GRAPH_OFFSET,
                       LENGTH,
                       DIRECTION,
                       UP_DIRECTION)

    # Attributes that may be set by user from the Set Parameters Dialog.
    # Add to this list any attribute thant User should be able to modify in
    # order to set the asset structure limbs parameters properly.
    # Note: TYPE has been disabled, so it does not appear in the
    # set_parameters_dialog
    USER_SETTINGS = (
        # TYPE,
        SIDE,
        # BUILD_TYPE,
        # OTHER_TYPE,
        SEGMENTS, AUTO_FOLLOW, AUTO_MIRROR, ADD_FK,
        IS_FK_CHAIN,
        ADD_IK,
        FK_ORIENT_SWITCH, FK_PARENT_SWITCH, IK_PARENT_SWITCH, ADD_RIBBON,
        SECTIONS, ADD_MID_ANIMS, AIM_VECTOR, UP_VECTOR, GRAPH_DIRECTION,
        SECONDARY_GRAPH_DIRECTION, GEOMETRIES_VISIBILITY_SWITCH, RIG_MODE)
    # Additional settings only for limbs of type Eye
    EYE_USER_SETTINGS = (CARTOON_STYLE, HERGE_STYLE)

    # List of all attributes that are connected to any type of
    # animation controller.
    ALL_ANIMS = (FK_ANIMS,
                 IK_ANIMS,
                 BEND_ANIMS,
                 BEND_EXTREME_ANIMS,
                 MICRO_ANIMS)

    # List of all attributes that should be symmetric when mirroring a limb.
    SYMMETRIC_ATTRIBUTES = (GRAPH_DIRECTION, SECONDARY_GRAPH_DIRECTION,
                            GRAPH_POSITION, GRAPH_OFFSET, DIRECTION)
    SIGNED_ATTRIBUTES = (AIM_VECTOR, UP_VECTOR)

    LIMB_SETTINGS = tuple(set(SYSTEM_SETTINGS + USER_SETTINGS))

    STRETCH_ATTRIBUTES = (STRETCH_AMOUNT, LENGTH1_OFFSET, LENGTH2_OFFSET)
