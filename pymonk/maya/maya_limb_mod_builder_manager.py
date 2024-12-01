from typing import List


from smks_core.logging import LOGGER
from smks_core.pymonk.limbs.base_limb_builder_manager import (
    BaseLimbBuilderManager)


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

    def build_mod(self, recursive=False):
        for mod_builder in self.mod_builders:
            mod_builder.build()
        if recursive:
            for child in self.limb.hierarchy.children:
                child.build_mod(recursive=recursive)

    def delete_mod(self, recursive: bool=False):
        """
        Delete the rig nodes of the limb.
        Args:
            recursive: Applies to all the limb's children if True.

        Returns:
            None
        """
        LOGGER.info(f'Deleting: {self} mod...')
        if recursive:
            for child in self.limb.hierarchy.children:
                child.delete_mod(recursive=recursive)
        for builder in self.mod_builders:
            builder.delete()
        self.limb.progress.run_progress_handlers()
