from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes \
    import MultiAttr, BoolAttr, ShortAttr


class DeprecatedAttributesEnum:
    # DEPRECATED ATTRIBUTES
    IK_SPLINE_LEADER_SKIN_JOINTS = MultiAttr('ik_spline_leader_skin_joints')
    IK_SPLINE_FOLLOWER_SKIN_JOINTS = MultiAttr('ik_spline_follower_skin_joints')

    RIBBON_SECTIONS = ShortAttr('ribbon_sections',
                                tooltip='Amount of follower joints the limbs '
                                        'Ribbon should have.')
    RIBBON_LEADER_SKIN_JOINTS = MultiAttr('ribbon_leader_skin_joints')
    RIBBON_FOLLOWER_SKIN_JOINTS = MultiAttr('ribbon_follower_skin_joints')
    RIBBON_LEADERS_DISPLAY = BoolAttr('ribbon_leaders_display')
    RIBBON_FOLLOWERS_DISPLAY = BoolAttr('ribbon_followers_display')
    RIBBON_LEADER_ANIM_NULLS = MultiAttr('ribbon_leader_anim_nulls')
    RIBBON_LEADER_ANIMS = MultiAttr('ribbon_leader_anims')
    RIBBON_FOLLOWER_ANIMS = MultiAttr('ribbon_follower_anims')

    ORIENT_SWITCH = 'orient_switch'
    FK_CONTROLLERS = 'fk_controllers'
