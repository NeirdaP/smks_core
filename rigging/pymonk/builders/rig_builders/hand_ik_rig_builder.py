import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.pymonk_exceptions import (
    JointChainTooShortError, MissingPymelLimbAttributeError)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.rigging.smart_create import get_matrix_from_position
from smks_core.utils.maya.xforms import MayaXforms

SYSTEM_NODES = Ae.SYSTEM_NODES


class HandIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    ik_base_anim = item_limb_property(Ae.IK_BASE_ANIM, None)
    ik_offset_anim = item_limb_property(Ae.IK_OFFSET_ANIM, None)

    @property
    def default_leader_index(self):
        return 1

    def _create_ik_handle(self):
        """
        Create an ikHandle on self.ik_joints
        """
        joints = list(self.skin_joints)
        try:
            if self.tip_joint:
                joints.append(self.tip_joint)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
        joints_amount = len(joints)
        if joints_amount == 1:
            raise JointChainTooShortError(f'Expecting at least 2 joints to '
                                          f'create an Ik SC Solver, got '
                                          f'{joints_amount}.')
        # create the IK
        name = self._get_name('ikHandle')
        solver = 'ikSCsolver'

        LOGGER.info(f'pm.ikHandle(sj={self.skin_joints[0]}, '
                    f'ee={self.skin_joints[-1]}, solver={solver}, '
                    f'n=\'{name}\')')
        self.ik_handle, effector = pm.ikHandle(sj=joints[0], ee=joints[-1],
                                               solver=solver, n=name)
        pm.hide(self.ik_handle)
        self.pymel_limb.connect_multi_element(self.ik_handle, SYSTEM_NODES)

    def _create_ik_base_anim(self):
        """
        Create an ik_anim and a child ik_offset_anim controller that allow the
        animation of the hand's ik chain root joint.
        joint position.
        """
        root_ik_jnt = self.ik_joints[0]
        radius = root_ik_jnt.radius.get()
        root_ik_position = pm.xform(root_ik_jnt, q=True, ws=True, t=True)
        matrix = get_matrix_from_position(root_ik_position)
        null = self._create_null('ik_anim', parent=self.ik_anim_grp,
                                 matrix=matrix)
        scale = (radius, ) * 3
        matrix = pm.xform(root_ik_jnt, q=True, ws=True, matrix=True)
        self.ik_base_anim = self._create_ik_anim(
            'ik', shape_preset=ShapePresets.SQUARE, parent=null,
            scale=scale, matrix=matrix, transform_type=MayaXforms.JOINT)
        pm.makeIdentity(self.ik_base_anim, t=False, r=True, s=False, apply=True)
        self.ik_base_anim.drawStyle.set(2)
        self.ik_base_anim.radius.set(cb=False)

        self._create_ik_offset_anim(scale, matrix)
        pm.parentConstraint(self.ik_offset_anim, root_ik_jnt)

    def _connect_hand_skin_rotation(self):
        """
        Connect hand twist rotation into parent's last leader_anim_null's
        twist rotation (to have the hand twisting the forearm).
        :return:
        """
        pm.connectAttr(self.skin_joints[0].ry,
                       self.parent.bend_extreme_anim_nulls[-1].ry)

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
        self._connect_hand_skin_rotation()
        self._parent_followers_ik_handles()
        self._create_children_anims_anchor()

        self._rig_visibility()
        self._connect_ik_state()

        self._create_or_update_limb_anim_set(anim_type_attributes=(
            Ae.IK_ANIMS,))

        self._connect_stretch_attributes()

        self._post_build()
