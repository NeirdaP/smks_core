from smks_core.logging import LOGGER, Indent
from smks_core.pymonk.assets.maya.limbs.builders.eye.abstract_eye_builder import (
    AbstractEyeBuilder)


class EyeRigBuilder(AbstractEyeBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def core(self):
        return 'EyeCoreRigBuilder'

    @property
    def cornea(self):
        return 'EyeCorneaRigBuilder'

    @property
    def eyeball(self):
        return 'EyeEyeballRigBuilder'

    @property
    def iris(self):
        return 'EyeIrisRigBuilder'

    @property
    def pupil(self):
        return 'EyePupilRigBuilder'

    @property
    def specular(self):
        return 'EyeSpecularRigBuilder'

    def build(self):
        ind = Indent(0)
        LOGGER.info(f'{ind.nt(1)}Building rig for: {self} ...')
        # self.check_naming_convention()
        sub_builders = self.sub_builders
        for sub_builder in sub_builders:
            sub_builder.build()

        for sub_builder in sub_builders:
            sub_builder.add_ffd()
        LOGGER.info(f'Done building rig for {self}.\n')
