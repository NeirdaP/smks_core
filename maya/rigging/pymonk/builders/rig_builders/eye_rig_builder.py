from smks_core.logging import LOGGER, Indent
from smks_core.maya.rigging.pymonk.builders.abstract_eye_builder import \
    AbstractEyeBuilder


class EyeRigBuilder(AbstractEyeBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        ind = Indent(0)
        LOGGER.info(f'{ind.nt(1)}Creating rig for: {self.label} ...')
        # self.check_naming_convention()
        for part in self.buildable_parts:
            part.create_rig()

        for part in self.buildable_parts:
            part.add_ffd()
        LOGGER.info(f'Done creating rig for {self.label}.\n')
