from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.limb import Limb
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.settings.limb_exceptions import \
    LimbModelError
from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings


class _AbstractMayaLimb(Limb):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

    def __init__(self, model=None, limb_settings=None):
        super(_AbstractMayaLimb, self).__init__()
        self._model = None
        self._limb_settings = None

        if not model and not limb_settings:
            raise ValueError('Please provide either an existing limb_model or '
                             'settings instance.')
        if model:
            self.model = model
        else:
            self.limb_settings = limb_settings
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
        # if not self._limb_settings:
        #     raise LimbModelError(f'Please specify settings for {self}.')
        return self._limb_settings

    @limb_settings.setter
    def limb_settings(self, limb_settings):
        assert isinstance(limb_settings, LimbSettings), \
            f'Expected settings of type LimbSettings, ' \
            f'got: {limb_settings} of type {type(limb_settings)}.'
        self._limb_settings = limb_settings

    @property
    def type(self):
        if self.model is None:
            return None
        LOGGER.debug(f'Getting type from self: {self}...')
        LOGGER.debug(f'self.model: {self.model}')
        return self.model.otherType.get()

    @property
    def increment(self):
        return self.model.increment.get()

    @property
    def label(self):
        core_name = self.model.otherType.get()
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def color(self):
        return self.model.color.get()
