from smks_core.rigging.pymonk.builders.rig_builders.base_rig_builder import \
    BaseRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import NoGuidesError, ExistingRigError


class PreRigBuilder(BaseRigBuilder):
    """
    RigBuilder that should be run prior to any other rig builder.
    """
    def __init__(self, pymel_limb, limb_settings):
        super(PreRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _check_guides(self):
        """
        Check if pymel_limbs has guides and raise an error if it doesn't.
        :raises:
            NoGuidesError: if self.pymel_limbs has no guides.
        """
        if not self.guides:
            raise NoGuidesError('No guides exist for this limbs, please create '
                                'them first.')

    def _check_skin_joints(self):
        """
        Check if pymel_limbs has skin_joints and raise an error to avoid
        the creation of a new rig on top of a previous one.
        :raises:
            ExistingRigError: if self.pymel_limbs has skin_joints.
        """
        if self.pymel_limb.get_skin_joints():
            raise ExistingRigError(
                'Some joints already exist for Limb {}'.format(self.limb_name))

    def build(self):
        self._pre_build()
        self._check_guides()
        self._check_skin_joints()
        self._post_build()

    def delete(self):
        pass


