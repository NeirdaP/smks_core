from typing import List

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.builders.mod_builders import RootModBuilder

from smks_core.pymonk.assets.maya.limbs._maya_limb_guides_builder_manager\
    import _MayaLimbGuidesBuilderManager
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class _MayaLimbModBuilderManager(_MayaLimbGuidesBuilderManager):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def mod_builder_names(self):
        # settings = self.build_settings
        settings = self.limb_settings
        return self._get_active_builders(settings.conditional_mod_builders)

    @property
    def mod_builders(self) -> List[RootModBuilder]:
        return self._get_builder_instances(self.mod_builder_names)

    @property
    def msh_grp(self) -> pm.nt.Transform:
        return self.get_element(Ae.MSH_GRP)

    def build_mod(self, recursive=False):
        for mod_builder in self.mod_builders:
            mod_builder.build()
        if recursive:
            for child in self.children:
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
            for child in self.children:
                child.delete_mod(recursive=recursive)
        for builder in self.mod_builders:
            builder.delete()
        self.run_progress_handlers()
