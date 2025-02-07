from typing import List

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.builders.rig_builders.post_rig_builder\
    import PostRigBuilder
from smks_core.pymonk.assets.maya.builders.rig_builders.rig_builder import (
    RigBuilder)

from smks_core.pymonk.assets.maya.limbs.models.limb_model_decorators import (
    unlock_model)

from smks_core.pymonk.exceptions import NotDeletedError

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.assets.maya.limbs._maya_limb_mod_builder_manager import (
    _MayaLimbModBuilderManager)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class _MayaLimbRigBuilderManager(_MayaLimbModBuilderManager):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def rig_builder_names(self):
        # settings = self.build_settings
        settings = self.limb_settings
        LOGGER.info(f'settings: {settings}')
        return self._get_active_builders(settings.conditional_rig_builders)

    @property
    def post_rig_builder_names(self):
        # settings = self.build_settings
        settings = self.limb_settings
        LOGGER.info(f'settings: {settings}')
        return self._get_active_builders(
                settings.conditional_post_rig_builders)

    @property
    def rig_builders(self) -> List[RigBuilder]:
        return self._get_builder_instances(self.rig_builder_names)

    @property
    def post_rig_builders(self) -> List[PostRigBuilder]:
        return self._get_builder_instances(self.post_rig_builder_names)

    def build_rig(self, recursive=False):
        LOGGER.info(f'Building {self} rig...')
        for rig_builder in self.rig_builders:
            LOGGER.info(f'    rig_builder {rig_builder}...')
            rig_builder.build()
        self.run_progress_handlers()
        if recursive:
            for child in self.children:
                child.add_handlers(self.handlers)
                child.build_rig(recursive=recursive)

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
        self.run_progress_handlers()
        if recursive:
            for child in self.children:
                child.add_handlers(self.handlers)
                child.build_post_rig(recursive=recursive)

    def delete_rig(self, recursive: bool=False):
        """
        Delete the rig nodes of the limb.
        Args:
            recursive: Applies to all the limb's children if True.

        Returns:
            None
        """
        if recursive:
            for child in self.children:
                child.add_handlers(self.handlers)
                child.delete_rig(recursive=recursive)
        LOGGER.info(f'Deleting: {self} rig...')
        for builder in self.rig_builders:
            builder.delete()
        self.run_progress_handlers()

    @unlock_model
    def delete_protected_groups(self):
        protected_groups = self.protected_groups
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
            
    def delete(self, protected_groups: bool=False, recursive: bool=False):
        """
        Delete current limb.
        Args:
            protected_groups: Set to True to delete protected groups.
            recursive: Set to True to recursively delete children limbs first.

        Returns:
            None
        """
        if recursive:
            for child in self.children:
                child.delete(recursive=recursive)
        LOGGER.info(f'Deleting: {self}')
        self.delete_rig()
        self.delete_mod()
        self.delete_guides()
        if protected_groups and self.protected_groups:
            self.delete_protected_groups()
        if self.model.type == PymonkEnum.ROOT:
            return
        self.delete_model()
        self.run_progress_handlers()
