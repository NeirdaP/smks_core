from smks_core.logging import LOGGER, Indent
from smks_core.pymonk.maya.builders.rig_builders.rig_builder import RigBuilder
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeRigBuilder(RigBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)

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
