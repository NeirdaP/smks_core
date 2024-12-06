from typing import List

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.pymonk.limbs.base_limb_builder_manager import (
    BaseLimbBuilderManager)
from smks_core.pymonk.maya.builders.rig_builders.rig_builder import RigBuilder

from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import unlock_model

from smks_core.pymonk.exceptions import NotDeletedError


class MayaLimbRigBuilderManager(BaseLimbBuilderManager):
    def __init__(self, limb):
        super().__init__(limb)

    @property
    def rig_builder_names(self):
        # settings = self.build_settings
        settings = self.limb.settings
        LOGGER.info(f'settings: {settings}')
        return self._get_active_builders(settings.conditional_rig_builders)

    @property
    def rig_builders(self) -> List[RigBuilder]:
        return self.get_builders(self.limb, self.rig_builder_names)

    def build(self, recursive=False):
        LOGGER.info(f'Building {self} rig...')

        # for rig_builder in self.rig_builders:
        #     LOGGER.info(f'    rig_builder {rig_builder}...')
        [rig_builder.build() for rig_builder in self.rig_builders]

        self.limb.progress.run_progress_handlers()

        if recursive:
            for child in self.limb.children:
                child.progress.add_handlers(self.limb.progress.handlers)
                child.rig.build(recursive=recursive)

    def delete(self, recursive: bool=False):
        """
        Delete the rig nodes of the limb.
        Args:
            recursive: Applies to all the limb's children if True.

        Returns:
            None
        """
        if recursive:
            for child in self.limb.children:
                child.progress.add_handlers(self.limb.progress.handlers)
                child.rig.delete(recursive=recursive)

        LOGGER.info(f'Deleting: {self.limb} rig...')
        for builder in self.rig_builders:
            builder.delete()

        self.limb.progress.run_progress_handlers()

    @unlock_model
    def delete_protected_groups(self):
        protected_groups = self.limb.protected_groups
        protected_groups.reverse()
        LOGGER.info(f'Deleting protected_groups: {protected_groups}')
        pm.select(clear=True)
        for group in protected_groups:
            children = pm.listRelatives(group, c=True)
            if children:
                pm.parent(children, world=True)
            pm.lockNode(group, lock=False)
            pm.delete(group)
            if pm.objExists(group):
                raise NotDeletedError(f' Cannot delete \'{group}\' as it has '
                                      'locked or read-only children.')
