import pymel.core as pm

from smks_core.src.maya.nodes.attributes.lock import lock_item_xforms
from smks_core.src.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.rigging.smart_create import get_matrix_from_position


class FootIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    # region Properties
    @property
    def ik_joints(self):
        return self.limb.ik_joints

    @property
    def ik_base_anim(self):
        return self.limb.ik_base_anim

    @property
    def ik_offset_anim(self):
        return self.limb.ik_offset_anim
    # endregion

    # region Static Methods
    @staticmethod
    def _get_default_foot_ik_anim_scale(guide_jnt):
        radius = guide_jnt.radius.get()
        return [radius, ] * 3
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        """
        Create ik rig for this limb
        Returns:
        """
        # self._pre_build()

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
        self._limit_non_twist_rotations()  # allow twist but no other rotation

        self._parent_ik_parent_limb_ik_handles()
        self._create_children_anims_anchor()

        self._rig_visibility()
        self._connect_ik_state()

        disconnect_inverse_scales(self.limb.fk_joints)
        disconnect_inverse_scales(self.limb.ik_joints)
        disconnect_inverse_scales(self.limb.extended_skin_joints)

        self._create_or_update_limb_anim_set(
                anim_type_attributes=(LimbAttribute.IK_ANIMS,))

        self._connect_stretch_attributes()

        # self._post_build()
    # endregion

    # region Private Methods
    def _create_foot_ik_anim(self):
        """
        Create a Cube shaped ik_controller for the foot.
        """
        guide_jnt = self.limb.guide_joints[0]
        scale = self._get_default_foot_ik_anim_scale(guide_jnt)
        foot_position = pm.xform(guide_jnt, q=True, ws=True, t=True)
        matrix = get_matrix_from_position(foot_position)
        kwargs = {'matrix': matrix}
        null = self._create_null('ik', parent=self.ik_anim_grp, **kwargs)
        ik_base_anim = self._create_ik_anim('ik',
                                            shape_preset=ShapePreset.CUBE,
                                            parent=null, scale=scale, **kwargs)
        self.connect_single(ik_base_anim, LimbAttribute.IK_BASE_ANIM)

        # create a 'snap target' locator for kinematics switch fk > ik
        ik_base_snap = self._create_locator('ik_snap',
                                            parent=self.limb.fk_anims[0],
                                            **kwargs)
        ik_base_snap.v.set(False)
        lock_item_xforms(ik_base_snap)
        self.connect_single(ik_base_snap,
                                          LimbAttribute.IK_BASE_SNAP)
        self._create_ik_offset_anim(scale, matrix)

        mult_scale_attr = self._get_mult_double3_attr(self.ik_base_anim.s,
                                                      self.ik_offset_anim.s,
                                                      extra_part='scale')
        pm.connectAttr(mult_scale_attr, self.ik_joints[0].s)
    # endregion
