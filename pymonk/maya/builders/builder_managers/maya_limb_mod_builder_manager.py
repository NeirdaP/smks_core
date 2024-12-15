from typing import List


from smks_core.logging import LOGGER
from smks_core.pymonk.limbs.base_limb_builder_manager import (
    BaseLimbBuilderManager)
from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import get_children_limbs


class MayaLimbModBuilderManager(BaseLimbBuilderManager):
    def __init__(self, limb):
        super().__init__(limb)

    @property
    def mod_builder_names(self):
        # settings = self.build_settings
        settings = self.limb.settings
        return self._get_active_builders(settings.conditional_mod_builders)

    @property
    def mod_builders(self) -> List:
        return self.get_builders(self.limb, self.mod_builder_names)

    def build(self, recursive=False):
        for mod_builder in self.mod_builders:
            mod_builder.build()
        if recursive:
            for child in get_children_limbs(self.limb):
                child.mod.build(recursive=recursive)

    def delete(self, recursive: bool=False):
        """
        Delete the rig nodes of the limb.
        Args:
            recursive: Applies to all the limb's children if True.

        Returns:
            None
        """
        LOGGER.info(f'Deleting: {self.limb} mod...')
        if recursive:
            for child in get_children_limbs(self.limb):
                child.mod.delete(recursive=recursive)
        for builder in self.mod_builders:
            builder.delete()
        self.limb.progress.run_progress_handlers()
