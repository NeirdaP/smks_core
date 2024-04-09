from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.fingers import Fingers
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)


class Toes(Fingers):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 1.5]
        # self.offset = (0, 0, 0)
        # self.up_direction = (0, 1, 0)
        self.direction = (0, -.5, 1)
        self.segments = 1
        self.length = 3
        self.width = self.length * 4
        self.add_ik = True

        # amount of toes required
        self.amount = 1

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributesEnum.ADD_FK, 'FkRigBuilder'),
            (AttributesEnum.ADD_IK, 'ToesRigBuilder'),
            (True, 'SkinRigBuilder'),
            # (AttributesEnum.ORIENT_SWITCH, 'OrientSwitchRigBuilder'),
            # (AttributesEnum.RIBBON, 'RibbonRigBuilder')
            (True, 'PostRigBuilder'),
        ]
