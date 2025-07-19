from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.xforms.pymel import set_limits
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.builders.rig_builders.post_rig_builder\
    import PostRigBuilder
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_limbs_of_build_type)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.src.python.maths.constants import AXES_VEC


class EyelidPostRigBuilder(PostRigBuilder):

    # region Properties
    @property
    def eye(self) -> MayaEyeLimb:
        """
        Identify a single eye limb with the same side
        Returns:

        """
        eye_limbs = get_limbs_of_build_type(limb_type=PymonkEnum.EYE,
                                            side=self.side,
                                            increment=self.increment)
        LOGGER.info(f'eye_limbs: {eye_limbs}')
        if len(eye_limbs) != 1:
            raise RuntimeError(f'Expected exactly 1 eye, got: {eye_limbs}')
        return eye_limbs[0]
    # endregion

    # region Public Methods
    def build(self):
        self._connect_eye_aim_rotations()
    # endregion

    # region Private Methods
    def _connect_eye_aim_rotations(self):
        """
        Connect Eye aim rotations into fk_chain_connected_nulls's rotation
        Returns:

        """
        eye = self.eye
        eye_system_skin = eye.eye_system_skin
        LOGGER.info(f'eye_system_skin: {eye_system_skin}')
        if eye_system_skin is None:
            raise ValueError(f'Expected eye_system_skin, got: '
                             f'{eye_system_skin}')
        nulls = self.fk_chain_connected_anim_nulls
        LOGGER.info(f'nulls: {nulls}')
        for null in nulls:
            cmds.connectAttr(f'{eye_system_skin}.r', f'{null}.r')
            self._add_rotations_limits(null)

    def _add_rotations_limits(self, null):
        """
        Make sure that the eyelid cannot rotate too far in order to preserve
        the model.
        """
        if not self.abs_aim_axis_name == 'y':
            raise NotImplementedError('Please implement for non-Y aim vector')
        set_limits(null, 'r',((-20, 20), (0, 0), (-10, 10)))
    # endregion

