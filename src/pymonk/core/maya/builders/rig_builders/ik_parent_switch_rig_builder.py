from smks_core.src.pymonk.core.exceptions.limbs.limb import TooManyLimbsError
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    space_switch_rig_builder import SpaceSwitchRigBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    recursive_get_space_switch_leaders)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    filter_limb_models)
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_from_model)


class IkParentSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """
    # region Properties
    @property
    def leader_items(self):
        return recursive_get_space_switch_leaders(self.parent)
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        # self._pre_build()
        self._create_ik_parent_space_switch()
        # self._post_build()
    # endregion

    # region Private Methods
    def _get_limb_ik_anim(self, build_type: str):
        """
        Get the foot limb through the filter_limb method, and returns its
        first ik anim controller.
        Args:
            build_type:

        Returns:
            first ik anim controller from foot limb.
        """
        filtered_limb_models = filter_limb_models(
                build_type=build_type, side=self.limb.side,
                increment=self.limb.increment)

        amount = len(filtered_limb_models)
        if not amount == 1:
            raise TooManyLimbsError(f'Expected exactly 1 {build_type} limb, '
                                    f'got: {filtered_limb_models}.')
        limb = get_maya_limb_from_model(filtered_limb_models[0])
        return limb.ik_anims[0]
    # endregion
