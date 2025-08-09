from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.rigging.facial import create


class FacialParts(object):
    def __init__(
            self, core_name='facial_part', parent=None,
            naming_convention=DEFAULT_NAMING_CONVENTION):
        super(FacialParts, self).__init__()
        self._parent = None
        if isinstance(parent, __class__):
            self._parent = parent
        self._naming_convention = naming_convention
        self._core_name = core_name

        self._base_joint = None
        self._skin_anim = None

        self.create_base_joint()

    @property
    def core_name(self):
        return self._core_name

    @property
    def naming_convention(self):
        return self._naming_convention

    @property
    def base_joint(self):
        return self._base_joint

    @property
    def skin_anim(self):
        return self._skin_anim

    def create_base_joint(self):
        self._base_joint = create.joint(
            core_name=self.core_name,
            naming_convention=self.naming_convention)

    def rig_joint(self):
        self._skin_anim = create.skin_anim(
            core_name=self.core_name,
            naming_convention=self.naming_convention)
