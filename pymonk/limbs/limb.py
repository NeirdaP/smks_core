from typing import Optional, List

from smks_core.pymonk.limb_model import LimbModel
from smks_core.pymonk.limbs.limb_progress_manager import LimbProgressManager
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_default_limb_settings
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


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

        self._progress = None

        self._default_settings = None

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    @property
    def model(self) -> LimbModel:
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
    def is_sided(self) -> bool:
        raise NotImplementedError()

    @property
    def attribute(self) -> object:
        raise NotImplementedError()

    @property
    def hierarchy(self) -> object:
        raise NotImplementedError()

    @property
    def progress(self) -> LimbProgressManager:
        if self._progress is None:
            self._progress = LimbProgressManager(self)
        return self._progress

    @property
    def protected_groups(self) -> List:
        raise NotImplementedError()

    @property
    def default_settings(self) -> LimbSettings:
        if self._default_settings is None:
            self._default_settings = get_default_limb_settings(self.build_type,
                                                               self.limb_label)
        return self._default_settings

    @property
    def settings(self) -> LimbSettings:
        if not self._limb_settings:
            self._limb_settings = self.default_settings
            for attr in LimbAttribute.USER_SETTINGS:
                setattr(self._limb_settings, attr,
                        self.attribute.get_value(attr))
        return self._limb_settings

    @settings.setter
    def settings(self, limb_settings):
        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected settings of type LimbSettings, got: '
                            f'{limb_settings} of type {type(limb_settings)}.')
        self._limb_settings = limb_settings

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

    def get_mirror_limb(self):
        raise NotImplementedError()

    def get_mirror_parent(self):
        raise NotImplementedError()
