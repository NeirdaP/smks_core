import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    JointChainTooShortError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.attributes.duplicate import duplicate_attribute
from smks_core.utils.maya.exceptions import AttributeNameError

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class HandIkRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    def __init__(self, pymel_limb, limb_settings):
        super(HandIkRigBuilder, self).__init__(pymel_limb, limb_settings)

    ik_anim = item_limb_property('ik_anim', None)

    def _create_ik_handle(self):
        """
        Create an ikHandle on self.ik_joints
        """
        joints = list(self.skin_joints)
        try:
            if self.tip_joint:
                joints.append(self.tip_joint)
        except pm.MayaAttributeError as e:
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

    def _connect_stretch_attributes(self):
        """
        Get the list of stretch control attributes from AttributesEnum,
        and for each follower of self.pymel_limb, duplicate those attributes
        from follower to self.ik_anim and then connects them backward,
        from self.ik_anim.attr to follower.attr.
        """
        ik_anim = self.ik_anim
        for follower in self.pymel_limb.get_followers():
            for attr_name in AttributesEnum.STRETCH_ATTRIBUTES:
                pymel_limb_attr = follower.get_attribute(attr_name)
                add_attr(ik_anim, pymel_limb_attr.type(), attr_name)
                try:
                    attr = duplicate_attribute(pymel_limb_attr, ik_anim)
                except AttributeNameError as e:
                    attr = pm.Attribute(f'{ik_anim}.{attr_name}')
                    LOGGER.warning(f'{e} Connecting existing attribute {attr}.')
                follower.connect_attr(attr, attr_name)

    def build(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        self._pre_build()

        self._create_groups()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)
        self.ik_anim = self._create_ik_tip_anim()
        self._blend_joint_chains()
        self._parent_followers_ik_handles()
        self._create_children_controllers_anchor()
        self._create_anim_set(attributes=(AttributesEnum.IK_ANIMS,))

        self._connect_stretch_attributes()

        self._post_build()
