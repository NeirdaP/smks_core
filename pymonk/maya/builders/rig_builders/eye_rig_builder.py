from smks_core.logging import LOGGER, Indent
from smks_core.pymonk.maya.builders.eye.abstract_eye_builder import (
    AbstractEyeBuilder)


class EyeRigBuilder(AbstractEyeBuilder):

    def build(self):
        ind = Indent(0)
        LOGGER.info(f'{ind.nt(1)}Building rig for: {self} ...')
        # self.check_naming_convention()
        # sub_builders = self._sub_builders
        # for sub_builder in sub_builders:
        #     sub_builder.build()
        LOGGER.info('Doing nothing...')
        # for sub_builder in sub_builders:
        #     sub_builder.add_ffd()
        LOGGER.info(f'Done building rig for {self}.\n')
