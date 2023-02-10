from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder.eye_base_builder\
    import EyeBaseBuilder
from ._abstract import EyeBuilder


class EyeRigBuilder(EyeBaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeRigBuilder, self).__init__(pymel_limb, limb_settings)

    @property
    def builders(self):
        """
        builders

        :return: every part than can be built and inherits from
        _abstract_builder
        :rtype: list
        """
        return [part for part in self.buildable_parts if isinstance(
            part, EyeBuilder)]

    def create(self):

        # self.check_naming_convention()
        for part in self.buildable_parts:
            part.create_rig()

        for part in self.buildable_parts:
            part.add_ffd()
        LOGGER.info('Done creating rig.')
