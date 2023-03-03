import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRigError

from smks_core.rigging.pymonk.maya_limb.builders.root_builders.root_mod_builder import RootModBuilder


class RootRigBuilder(RootModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _reparent_child(self, child_limb):
        LOGGER.info('reparent_child')
        LOGGER.info('child_limb : {}'.format(child_limb))
        child_mirror = False
        last_joint_mirror = self.pymel_limb.get_skin_joints()[-1]
        last_ctrl_mirror = self.pymel_limb.get_controllers()[-1]
        if pm.hasAttr(child_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
            child_mirror = True
            if pm.hasAttr(self.pymel_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
                last_joint_mirror = self.pymel_limb.get_skin_joints_mirror()[-1]
                last_ctrl_mirror = self.pymel_limb.get_controllers_mirror()[-1]
        # reparent joints
        pm.parent(child_limb.get_skin_joints()[0],
                  self.pymel_limb.get_skin_joints()[-1])

        if child_mirror:
            pm.parent(child_limb.get_skin_joints_mirror()[0],
                      last_joint_mirror)

        if child_limb.get_controllers():
            child_ctrl_null = pm.listRelatives(
                child_limb.get_controllers()[0], p=True)[0]
            if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
                pm.parentConstraint(self.pymel_limb.get_skin_joints()[-1],
                                    child_ctrl_null,
                                    mo=True)
                if child_mirror:
                    child_ctrl_null_mirror = pm.listRelatives(
                        child_limb.get_controllers_mirror()[0], p=True)[0]
                    pm.parentConstraint(last_joint_mirror,
                                        child_ctrl_null_mirror,
                                        mo=True)
            else:
                if pm.getAttr(self.pymel_limb.ik_fk) == 0:
                    pm.parent(child_ctrl_null,
                              self.pymel_limb.get_controllers()[-1])
                    if child_mirror:
                        child_ctrl_null_mirror = pm.listRelatives(
                            child_limb.get_controllers_mirror()[0], p=True)[0]
                        pm.parent(child_ctrl_null_mirror, last_ctrl_mirror)

    def create(self):
        LOGGER.info('Rigging {}...'.format(self.pymel_limb))
        if not self.pymel_limb.get_guides():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise MissingGuidesError(
                'No guides exist for this limb, please create them first.')
        # Check if some skin_joints connected to pymel_limb already exist
        if self.pymel_limb.get_skin_joints():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingRigError(
                'Some joints already exist for Limb {}'.format(self.limb_name))

        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)
        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')
        return
