from smks_core.rigging.pymonk.limbs.settings.side_limb_settings \
    import SideLimbSettings
from smks_core.rigging.pymonk.builders.rig_builders.\
    fk_orient_switch_rig_builder import FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder \
    import FkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.\
    ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.pre_rig_builder \
    import PreRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ribbon_rig_builder \
    import RibbonRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import (AttributesEnum as Ae)


class Ear(SideLimbSettings):
    def __init__(self):
        super(Ear, self).__init__()
        self.sections = 5
        self.segments = 2
        self.length = 5

        # Maya scene coordinates
        self.offset = (8, 0, 0)
        self.up_direction = (0, 0, -1)

        # QGraphicsScene coordinates
        self.graph_offset = [2, 0]
        self._conditional_rig_builders = (
            (None, PreRigBuilder),
            (Ae.ADD_FK, FkRigBuilder),
            (Ae.ADD_IK, IkRigBuilder),
            (None, SkinRigBuilder),
            (Ae.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (Ae.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            (Ae.ADD_RIBBON, RibbonRigBuilder),
            (None, PostRigBuilder))
