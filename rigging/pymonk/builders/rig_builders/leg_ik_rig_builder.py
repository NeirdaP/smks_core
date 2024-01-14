from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)


class LegIkRigBuilder(IkRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        super().build()
        self._set_ik_state(1)

        # self.switch_anim.ik.set(lock=False)
        # self.switch_anim.ik.set(True, lock=True)
