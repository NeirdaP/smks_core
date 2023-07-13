from smks_core.rigging.pymonk.limbs.limb import Limb
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.limb_settings import LimbSettings
from smks_core.rigging.pymonk.limbs.limb_settings.limb_exceptions import \
    LimbModelError
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class _AbstractMayaLimb(Limb):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

    def initialize_limb_model(self):
        self._model = MayaLimbModel(self.limb_settings)

    def __init__(self, model=None, limb_settings=None):
        super(_AbstractMayaLimb, self).__init__()
        self._model = None
        self._limb_settings = None

        if not model and not limb_settings:
            raise ValueError('Please provide either an existing limb_model or '
                             'limb_settings instance.')
        if model:
            self.model = model
        if limb_settings:
            self.limb_settings = limb_settings

        if not self.model:
            self.initialize_limb_model()

        self.model = model
        assert self.model, f'Expected model got: {self.model}.'

    @property
    def model(self):
        if not self._model:
            raise LimbModelError(f'Please specify a model for {self}.')
        return self._model

    @model.setter
    def model(self, model):
        assert isinstance(model, MayaLimbModel), f'Expected model of type ' \
                                                 f'LimbModel, got: {model} of '\
                                                 f'type {type(model)}.'
        self._model = model

    @property
    def limb_settings(self):
        if not self._limb_settings:
            raise LimbModelError(f'Please specify limb_settings for {self}.')
        return self._limb_settings

    @limb_settings.setter
    def limb_settings(self, limb_settings):
        assert isinstance(limb_settings, LimbSettings), \
            f'Expected limb_settings of type LimbSettings, ' \
            f'got: {limb_settings} of type {type(limb_settings)}.'
        self._limb_settings = limb_settings

    @classmethod
    def recursively_get_root_limb(cls, limb):
        """
        Recursively return the highest limbs of type root of the chain
        (Bottom-up method)
        :param limb:
        :type limb:
        :return:
        :rtype:
        """
        if limb.model is None and limb.type == PymonkEnum.ROOT:
            return limb
        else:
            return cls.recursively_get_root_limb(limb.parent_limb)
