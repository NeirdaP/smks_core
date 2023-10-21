from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_guides_manager import \
    MayaLimbGuidesManager


class MayaLimbModManager(MayaLimbGuidesManager):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def mod_builders(self):
        return self.limb_settings.get_mod_builders(self.model)

    def build_mod(self, recursive=False):
        for mod_builder in self.mod_builders:
            mod_builder.build()
        if recursive:
            for child in self.children:
                child.build_mod(recursive=recursive)

    def delete_mod(self, recursive=False):
        """
        Delete the rig nodes of the limb.
        :param recursive: Applies to all the limb's children if True.
        :return: None
        """
        LOGGER.info(f'Deleting: {self} mod...')
        if recursive:
            for child in self.children:
                child.delete_mod(recursive=recursive)
        for builder in self.mod_builders:
            builder.delete()
