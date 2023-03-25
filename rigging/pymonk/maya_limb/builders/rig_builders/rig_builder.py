from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder import BaseRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_rig_builder import FkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder import IkRigBuilder


class RigBuilder(BaseRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RigBuilder, self).__init__(pymel_limb, limb_settings)
        self._fk_rig_builder = FkRigBuilder(pymel_limb, limb_settings)
        self._ik_rig_builder = IkRigBuilder(pymel_limb, limb_settings)
        self._ribbon_rig_builder = None  # RibbonRibBuilder()
        self._constraint_switch_builder = None  # ConstraintSwitchBuilder()

    @property
    def fk_rig_builder(self):
        return self._fk_rig_builder

    @property
    def ik_rig_builder(self):
        return self._ik_rig_builder

    def create(self):
        """
        Create an entire limb rig depending on its settings. Default is FK Only
        :return:
        :rtype:
        """
        self._pre_create()

        # Build FK
        self.fk_rig_builder.create()

        # Build IK
        if self.ik_fk:
            LOGGER.info(f'Ik Fk state is {self.ik_fk} on {self.pymel_limb}.')
            # self.ik_rig_builder.create()

        # Add Ribbon

        # Add Constraint Switches

        self._post_create()
