from abc import abstractmethod

from pymel.core.nodetypes import Transform

from smks_core.pymonk.exceptions import LimbTypeError
from smks_core.pymonk.limbs.limb import Limb


class RootMixin(Limb):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)
        if not self.is_root:
            raise LimbTypeError(f'Expected root, got: {maya_limb_model}')

    @property
    @abstractmethod
    def asset_name(self) -> str:
        ...

    @property
    @abstractmethod
    def msh_grp(self) -> Transform:
        ...

    @asset_name.setter
    @abstractmethod
    def asset_name(self, new_name):
        ...

    @property
    @abstractmethod
    def background_path(self):
        ...

    @background_path.setter
    @abstractmethod
    def background_path(self, path):
        ...

    @property
    @abstractmethod
    def background_pos(self):
        ...

    @background_pos.setter
    @abstractmethod
    def background_pos(self, path):
        ...

    @property
    @abstractmethod
    def background_scale(self):
        ...

    @background_scale.setter
    @abstractmethod
    def background_scale(self, pos):
        ...
