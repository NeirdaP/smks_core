from smks_core.logging import LOGGER
from smks_core.pymonk.maya.builders.decorators import log_build
from smks_core.pymonk.maya.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class FkRigBuilder(_BaseRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.FK, })

    # region Public Methods
    @log_build
    def build(self):
        # self._pre_build()
        self._init_attributes()
        self._create_groups()
        self._create_skin_joints()
        self._create_blend_skin_joints()
        self._create_anims()
        self._create_or_update_limb_anim_set()
        # self._post_build()
    # endregion

    # region Private Methods
    def _init_attributes(self):
        """Add an fk attribute to the MayaLimbModel."""
        self.limb.attribute.add(LimbAttribute.FK)
    # endregion
