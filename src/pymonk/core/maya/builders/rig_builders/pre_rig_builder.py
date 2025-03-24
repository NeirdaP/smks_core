from smks_core.src.pymonk.core.exceptions.builders import ExistingRigError
from smks_core.src.pymonk.core.exceptions.limbs.guides import NoGuidesError
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.rig_builder import RigBuilder


class PreRigBuilder(RigBuilder):
    """
    RigBuilder that should be run prior to any other rig builder.
    """
    # region Public Methods
    @log_build
    def build(self):
        # self._pre_build()
        self._check_guides()
        self._check_skin_joints()
        self._check_anims()
        # self._post_build()
    # endregion

    # region Private Methods
    def _check_guides(self):
        """
        Check if pymel_limbs has guides and raise an error if it doesn't.
        Raises:
            NoGuidesError: if self.pymel_limbs has no guides.
        """
        self._check_root_model_parent()
        if not self.limb.guides:
            raise NoGuidesError('No guides exist for this limbs, please '
                                'create them first.')

    def _check_skin_joints(self):
        """
        Check if pymel_limbs has skin_joints and raise an error to avoid
        the creation of a new rig on top of a previous one.
        Raises:
            ExistingRigError: if self.pymel_limbs has skin_joints.
        """
        if self.limb.skin_joints:
            raise ExistingRigError(f'Some joints already exist for Limb '
                                   f'{self.unique_label}')

    def _check_anims(self):
        """
        Check if models (LimbModel) has anim controllers and raise an
        error to avoid the creation of a new rig on top of a previous one.
        Raises:
            ExistingRigError: if self.pymel_limbs has skin_joints.
        """
        if self.limb.anims:
            raise ExistingRigError(f'Some animation controllers already exist '
                                   f'for Limb {self.unique_label}')
    # endregion
