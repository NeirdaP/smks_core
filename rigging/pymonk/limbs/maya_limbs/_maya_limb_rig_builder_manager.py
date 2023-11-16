from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limbs.maya_limbs._maya_limb_mod_builder_manager\
    import _MayaLimbModBuilderManager
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)


class _MayaLimbRigBuilderManager(_MayaLimbModBuilderManager):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def rig_builder_names(self):
        self.set_rig_builder_names(self.limb_settings.conditional_rig_builders)
        return self._get_conditional_builders(Ae.RIG_BUILDER_NAMES)

    @property
    def rig_builders(self):
        return self._get_builder_instances(self.rig_builder_names)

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

    def delete_rig(self, recursive=False):
        """
        Delete the rig nodes of the limb.
        :param recursive: Applies to all the limb's children if True.
        :return: None
        """
        if recursive:
            for child in self.children:
                child.add_handlers(self.handlers)
                child.delete_rig(recursive=recursive)
        LOGGER.info(f'Deleting: {self} rig...')
        for builder in self.rig_builders:
            builder.delete()
        self.run_progress_handlers()
            
    def delete(self, recursive=False):

        if recursive:
            for child in self.children:
                child.delete(recursive=recursive)
        LOGGER.info(f'Deleting: {self}')
        self.delete_rig()
        self.delete_mod()
        self.delete_guides()
        if self.model.type == PymonkEnum.ROOT:
            return
        self.delete_model()
