import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model import MayaLimbModel

from smks_core.rigging.pymonk.limbs.maya_limbs._abstract_maya_limb import \
    _AbstractMayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_decorators import unlock_model
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaLimbHierarchyManager(_AbstractMayaLimb):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a model)
    """
    def __init__(self):
        super().__init__()
        self._model = None

    def _init_from_model(self):
        assert self.model, f'Expected model got: {self.model}.'
        self.limb_settings = LimbSettingsManager.get_from_pymel_limb(self.model)

    @property
    def model(self):
        # if not self._model:
        #     raise LimbModelError(f'Please specify a model for {self}.')
        return self._model

    @model.setter
    def model(self, model):
        assert isinstance(model, self._LIMB_MODEL_TYPE), (
            f'Expected model of type {self._LIMB_MODEL_TYPE}, got: {model} of '
            f'type {type(model)}.')
        self._model = model
        self._init_from_model()

    def get_parent_model(self):
        model = self.model
        _type = self._LIMB_MODEL_TYPE
        assert isinstance(model, _type), (f'Expected a model of type: {_type}, '
                                          f'got: {model} of type: {type(model)}'
                                          f'.')
        parent_relatives = pm.listRelatives(model,
                                            type=self._LIMB_MODEL_TYPE, p=True)
        if not parent_relatives:
            return None

        # optimize : remove later
        if len(parent_relatives) > 1:
            raise IndexError(f'Expected only one parent relative for {model}, got '
                             f'{parent_relatives}')
        return parent_relatives[0]

    def get_models_children(self):
        return pm.listRelatives(self.model, type=self._LIMB_MODEL_TYPE,
                                children=True)
