import pymel.core as pm

from smks_core.pymonk.limbs.maya_limbs._abstract_maya_limb import \
    _AbstractMayaLimb
from smks_core.pymonk.limbs.maya_limbs.model.maya_limb_model import \
    MayaLimbModel


class _MayaLimbHierarchyManager(_AbstractMayaLimb):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a model)
    """
    def __init__(self):
        super().__init__()
        self._model = None

    def _init_from_model(self):
        pass

    @property
    def model(self):
        # if not self._model:
        #     raise LimbModelError(f'Please specify a model for {self}.')
        return self._model

    @model.setter
    def model(self, model: MayaLimbModel):
        # assert isinstance(model, self._LIMB_MODEL_TYPE), (
        #     f'Expected model of type {self._LIMB_MODEL_TYPE}, got: {model} of '
        #     f'type {type(model)}.')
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
            raise IndexError(f'Expected only one parent relative for {model}, '
                             f'got {parent_relatives}')
        return parent_relatives[0]

    def get_models_children(self):
        return pm.listRelatives(self.model, type=self._LIMB_MODEL_TYPE,
                                children=True)
