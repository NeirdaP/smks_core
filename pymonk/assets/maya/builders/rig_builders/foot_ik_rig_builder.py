import pymel.core as pm

from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.assets.maya.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.pymonk.assets.maya.builders.tools import lock_item_xforms
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_properties import item_limb_property
from smks_core.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.maya.rigging.smart_create import get_matrix_from_position

SYSTEM_NODES = Ae.SYSTEM_NODES


class FootIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    ik_tip_anim = item_limb_property(Ae.IK_TIP_ANIM, None)
    ik_base_anim = item_limb_property(Ae.IK_BASE_ANIM, None)
    foot_reverse_ik_anim = item_limb_property(Ae.FOOT_REVERSE_IK_ANIM, None)
    ik_offset_anim = item_limb_property(Ae.IK_OFFSET_ANIM, None)
    ik_base_snap = item_limb_property(Ae.IK_BASE_SNAP, None)
    # foot_reverse_ik_anim_offset_null = item_limb_property(
    #     AttributesEnum.FOOT_REVERSE_IK_ANIM_OFFSET, None)

    @staticmethod
    def _get_default_foot_ik_anim_scale(guide_jnt):
        radius = guide_jnt.radius.get()
        return [radius, ] * 3

    def _create_foot_ik_anim(self):
        """
        Create a Cube shaped ik_controller for the foot.
        """
        guide_jnt = self.guide_joints[0]
        scale = self._get_default_foot_ik_anim_scale(guide_jnt)
        foot_position = pm.xform(guide_jnt, q=True, ws=True, t=True)
        matrix = get_matrix_from_position(foot_position)
        kwargs = {'matrix': matrix}
        null = self._create_null('ik', parent=self.ik_anim_grp, **kwargs)
        self.ik_base_anim = self._create_ik_anim(
            'ik', shape_preset=ShapePreset.CUBE, parent=null, scale=scale,
            **kwargs)

        # create a 'snap target' locator for kinematics switch fk > ik
        ik_base_snap = self._create_locator('ik_snap', parent=self.fk_anims[0],
                                            **kwargs)
        ik_base_snap.v.set(False)
        lock_item_xforms(ik_base_snap)
        self.ik_base_snap = ik_base_snap
        self._create_ik_offset_anim(scale, matrix)

        mult_scale_attr = self._get_mult_double3_attr(self.ik_base_anim.s,
                                                      self.ik_offset_anim.s,
                                                      extra_part='scale')
        pm.connectAttr(mult_scale_attr, self.ik_joints[0].s)

    def build(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        self._pre_build()

        self._init_attributes()
        self._create_groups()
        self._create_tip_joint()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)
        # self._create_foot_ik_controller()
        self._create_ik_handle()
        self._create_foot_ik_anim()
        self._create_reverse_ik_tip_anim()
        self._blend_joint_chains()

        self._constrain_parent_last_bend_extreme_anim_null()
        self._limit_non_twist_rotations() # allow twist but no other rotation

        self._parent_followers_ik_handles()
        self._create_children_anims_anchor()

        self._rig_visibility()
        self._connect_ik_state()

        disconnect_inverse_scales(self.fk_joints)
        disconnect_inverse_scales(self.ik_joints)
        disconnect_inverse_scales(self.extended_skin_joints)

        self._create_or_update_limb_anim_set(anim_type_attributes=(
            Ae.IK_ANIMS,))

        self._connect_stretch_attributes()

        self._post_build()
