from typing import List


from smks_core.logging import LOGGER
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.maya.builders.rig_builders.post_rig_builder import (
    PostRigBuilder)


class MayaLimbPostRigBuilderManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)

    @property
    def post_rig_builder_names(self):
        # settings = self.build_settings
        settings = self.limb.limb_settings
        LOGGER.info(f'settings: {settings}')
        return self._get_active_builders(
                settings.conditional_post_rig_builders)

    @property
    def post_rig_builders(self) -> List[PostRigBuilder]:
        return self._get_builder_instances(self.post_rig_builder_names)

    def build_post_rig(self, recursive: bool=False):
        """
        Run any post rig builders found from the limbs. Post rig builders are
        optional builder that should be run after the build rig method.
        For instance, the Ik Hand Space Switch builder requires the head
        controller to be generated properly.
        Args:
            recursive: Set to True if all children limb should run their own
            post_rig builders (bool).

        Returns:
            None
        """
        LOGGER.info(f'Building {self} post rig...')
        for post_rig_builder in self.post_rig_builders:
            LOGGER.info(f'    post_rig_builder {post_rig_builder}...')
            post_rig_builder.build()
        self.limb.progress.run_progress_handlers()
        if recursive:
            for child in self.limb.children:
                child.add_handlers(self.limb.progress.handlers)
                child.build_post_rig(recursive=recursive)
