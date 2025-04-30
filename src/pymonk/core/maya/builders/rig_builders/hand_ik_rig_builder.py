import pymel.core as pm

from smks_core.src.logging import LOGGER
from smks_core.src.maya.bounding_boxes import get_dimensions_from_transforms
from smks_core.src.maya.nodes.attributes.get.pymel import check_attrs_dv
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.rigging.smart_create import get_matrix_from_position
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs_recursive)


class HandIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    # region Properties
    @property
    def default_leader_index(self):
        return 1
    # endregion

    # region Public Methods
    def build(self):
        """
        create the whole rig of this limbs
        """
        self._pre_build()
        self._init_attributes()
        self._create_groups()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)
        self._create_ik_base_anim()
        self._blend_joint_chains()

        self._constrain_parent_last_bend_extreme_anim_null()
        self._limit_non_twist_rotations()  # allow twist but no other rotation

        self._parent_ik_parent_limb_ik_handles()
        self._create_children_anims_anchor()

        self._rig_visibility()
        self._connect_ik_state()

        self._create_or_update_limb_anim_set(
                anim_type_attributes=(LimbAttribute.IK_ANIMS,))

        self._connect_stretch_attributes()
        check_attrs_dv(self.parent.stretch_amount_attr, pm.PyNode(
            self.limb.ik_base_anim.stretch_amount))

        self._post_build()

    def get_entire_hand_dimensions(self) -> tuple:
        """
        Returns: tuple of three times the greater dimension from the bounding
        box of all descendants' tip guides, including self.base_guide.
        """
        # limbs = self.limb.get_children(recursive=True)
        limbs = get_children_limbs_recursive(self.limb)
        tip_guides = [limb.tip_guide for limb in limbs]
        tip_guides.insert(0, self.limb.base_guide)
        LOGGER.info(f'Getting dimensions from tip_guides: {tip_guides}...')
        dimensions = get_dimensions_from_transforms(tip_guides)
        LOGGER.info(f'dimensions: {dimensions}')
        # b_box = get_transforms_bounding_box(limb_models)
        # draw_bounding_box(b_box)
        return (max(dimensions),) * 3
    # endregion

    # Private Methods
    def _do_create_ik_base_anim(self, null, scale, matrix):
        ik_base_anim = self._create_ik_anim('ik',
                shape_preset=ShapePreset.SHIFTEDCUBE, parent=null, scale=scale,
                matrix=matrix, transform_type=MayaXform.JOINT)
        self.connect_single(ik_base_anim,
                                          LimbAttribute.IK_BASE_ANIM)
        pm.makeIdentity(ik_base_anim, t=False, r=True, s=False, apply=True)
        ik_base_anim.drawStyle.set(2)
        ik_base_anim.radius.set(cb=False)

    def _create_ik_base_anim(self):
        """
        Create an ik_anim and a child ik_offset_anim controller that allow the
        animation of the hand's ik chain root joint.
        joint position.
        """
        root_ik_jnt = self.limb.ik_joints[0]
        radius = root_ik_jnt.radius.get()
        root_ik_position = pm.xform(root_ik_jnt, q=True, ws=True, t=True)
        matrix = get_matrix_from_position(root_ik_position)
        null = self._create_null('ik_anim', parent=self.ik_anim_grp,
                                 matrix=matrix)
        # scale = (radius, ) * 3
        scale = self.get_entire_hand_dimensions()

        matrix = pm.xform(root_ik_jnt, q=True, ws=True, matrix=True)

        self._do_create_ik_base_anim(null, scale, matrix)
        self._create_ik_offset_anim(scale, matrix)

        ik_offset_anim = self.limb.ik_offset_anim
        pm.parentConstraint(ik_offset_anim, root_ik_jnt)
        mult_scale_attr = self._get_mult_double3_attr(self.limb.ik_base_anim.s,
                                                      ik_offset_anim.s,
                                                      extra_part='scale')
        pm.connectAttr(mult_scale_attr, root_ik_jnt.s)
    # endregion
