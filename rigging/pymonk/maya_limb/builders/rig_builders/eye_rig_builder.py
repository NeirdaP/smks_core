from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.maya_limb.builders.eye.eye_base_builder import \
    EyeBaseBuilder


class EyeRigBuilder(EyeBaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeRigBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        ind = Indent(0)
        LOGGER.info('{}Creating rig for: {} ...'.format(
            ind.nt(1), self.pymel_limb))
        # self.check_naming_convention()
        for part in self.buildable_parts:
            part.create_rig()

        for part in self.buildable_parts:
            part.add_ffd()
        LOGGER.info('Done creating rig for {}.\n'.format(self.pymel_limb))

    def delete(self):
        pass
