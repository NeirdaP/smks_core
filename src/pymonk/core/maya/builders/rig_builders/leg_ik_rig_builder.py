from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.HingeIkRigBuilder import \
    HingeIkRigBuilder


class LegIkRigBuilder(HingeIkRigBuilder):
    @log_build
    def build(self):
        super().build()
        self._set_ik_state(1)

        # self.switch_anim.ik.set(lock=False)
        # self.switch_anim.ik.set(True, lock=True)
