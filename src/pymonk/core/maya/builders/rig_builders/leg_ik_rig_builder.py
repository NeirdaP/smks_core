from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)


class LegIkRigBuilder(IkRigBuilder):
    @log_build
    def build(self):
        super().build()
        self._set_ik_state(1)

        # self.switch_anim.ik.set(lock=False)
        # self.switch_anim.ik.set(True, lock=True)
