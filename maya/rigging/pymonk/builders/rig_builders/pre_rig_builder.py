from smks_core.maya.rigging.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.maya.rigging.pymonk.pymonk_exceptions import (NoGuidesError,
                                                             ExistingRigError)


class PreRigBuilder(_BaseRigBuilder):
    """
    RigBuilder that should be run prior to any other rig builder.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _check_guides(self):
        """
        Check if pymel_limbs has guides and raise an error if it doesn't.
        :raises:
            NoGuidesError: if self.pymel_limbs has no guides.
        """
        self._check_root_model_parent()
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
        if self.skin_joints:
            raise ExistingRigError(f'Some joints already exist for Limb '
                                   f'{self.label}')

    def _check_anims(self):
        """
            Check if model (LimbModel) has anim controllers and raise an
            error to avoid the creation of a new rig on top of a previous one.
            :raises:
                ExistingRigError: if self.pymel_limbs has skin_joints.
            """
        if self.anims:
            raise ExistingRigError(f'Some animation controllers already exist '
                                   f'for Limb {self.label}')

    def build(self):
        self._pre_build()
        self._check_guides()
        self._check_skin_joints()
        self._check_anims()
        self._post_build()
