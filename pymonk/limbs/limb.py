from typing import Optional, List

from smks_core.pymonk.limb_model import LimbModel
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_limb_settings


class Limb(object):
    """
    In charge of:
        hierarchy attributes and connections
    """
    def __init__(self, model):
        """
        Args:
            model: LimbModel instance such as MayaLimbModel
        """
        super().__init__()
        self._model = model

        self._limb_settings = None

        self._model_manager = None

        self._hierarchy = None

        self._attribute = None
        self._elements = None

        self._naming = None

        self._graph_representation = None

        self._guide = None
        self._mod = None
        self._rig = None
        self._post_rig = None

        self._progress = None

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    @property
    def model(self) -> LimbModel:
        raise NotImplementedError()

    @property
    def parent(self) -> Optional['Limb']:
        raise NotImplementedError()

    @property
    def root(self) -> Optional['Limb']:
        raise NotImplementedError()

    @property
    def children(self) -> Optional[List['Limb']]:
        raise NotImplementedError()

    @property
    def build_type(self) -> str:
        raise NotImplementedError()

    @property
    def limb_label(self) -> str:
        raise NotImplementedError()

    @property
    def namespace(self) -> str:
        raise NotImplementedError()

    @property
    def asset_name(self) -> str:
        raise NotImplementedError()

    @asset_name.setter
    def asset_name(self, name: str):
        raise NotImplementedError()

    @property
    def increment(self) -> int:
        raise NotImplementedError()

    @property
    def side(self) -> str:
        raise NotImplementedError()

    @property
    def is_root(self) -> bool:
        raise NotImplementedError()

    @property
    def is_sided(self) -> bool:
        raise NotImplementedError()

    @property
    def attribute(self) -> object:
        raise NotImplementedError()

    @property
    def hierarchy(self) -> object:
        raise NotImplementedError()

    @property
    def progress(self) -> object:
        raise NotImplementedError()

    @property
    def protected_groups(self) -> List:
        raise NotImplementedError()

    @property
    def guide(self) -> object:
        raise NotImplementedError()

    @property
    def mod(self) -> object:
        raise NotImplementedError()

    @property
    def rig(self) -> object:
        raise NotImplementedError()

    @property
    def post_rig(self) -> object:
        raise NotImplementedError()

    @property
    def settings(self) -> LimbSettings:
        if not self._limb_settings:
            self._limb_settings = get_limb_settings(self.build_type,
                                                    self.limb_label)
            self.update_from_current_settings(self._limb_settings)
        return self._limb_settings

    @settings.setter
    def settings(self, limb_settings):
        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected settings of type LimbSettings, got: '
                            f'{limb_settings} of type {type(limb_settings)}.')
        self._limb_settings = limb_settings

    def update_from_current_settings(self, limb_settings: LimbSettings):
        """
        Update given limb_settings from self's settings.
        Args:
            limb_settings:
        """
        raise NotImplementedError()

    def set_level_of_detail(self, level, recursive):
        raise NotImplementedError()

    def delete(self, recursive: bool, protected_groups=None):
        raise NotImplementedError()

    def get_dict(self, config: bool=True) -> dict:
        raise NotImplementedError()

    def matches_build_type(self, limb_type) -> bool:
        return self.build_type == limb_type.lower()

    def matches_label(self, label) -> bool:
        return self.limb_label == label.lower()

    def matches_side(self, side) -> bool:
        return side is None or self.side == side

    def matches_increment(self, increment) -> bool:
        return increment is None or self.increment == increment

    def matches_namespace(self, namespace) -> bool:
        return namespace is None or self.namespace == namespace
