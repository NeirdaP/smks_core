from smks_core.logging import LOGGER
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_limb_settings
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry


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
        self._connections = None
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
    def model(self):
        return self._model

    @property
    def attribute(self):
        return self._attribute

    @property
    def hierarchy(self):
        return self._hierarchy

    @property
    def parent(self):
        return self.hierarchy.parent

    @property
    def progress(self):
        raise NotImplementedError()

    @property
    def guide(self):
        raise NotImplementedError()

    @property
    def mod(self):
        raise NotImplementedError()

    @property
    def rig(self):
        raise NotImplementedError()

    @property
    def post_rig(self):
        raise NotImplementedError()

    @property
    def namespace(self):
        raise NotImplementedError()

    @property
    def is_root(self) -> bool:
        LOGGER.info(f'self.hierarchy.parent: {self.hierarchy.parent}')
        LOGGER.info(f'self.attribute.build_type: {self.attribute.build_type}')
        return all([self.hierarchy.parent is None,
                    self.attribute.build_type == PymonkEnum.ROOT])

    @property
    def is_sided(self):
        return self.attribute.side_index in (1, 2)

    @property
    def settings(self):
        if not self._limb_settings:
            self._limb_settings = get_limb_settings(self.attribute.build_type,
                                                    self.attribute.limb_label)
            self.update_from_current_settings(self._limb_settings)
        return self._limb_settings

    def update_from_current_settings(self, limb_settings: LimbSettings):
        """
        Update given limb_settings from self's settings.
        Args:
            limb_settings:
        """
        raise NotImplementedError()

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
