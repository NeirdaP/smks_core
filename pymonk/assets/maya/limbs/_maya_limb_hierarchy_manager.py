from typing import Tuple, TypeVar, Type, List, Optional

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.limbs.maya_limb import MayaLimb
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ar)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.models.tools import (
    is_limb_model, get_limb_model_children)
from smks_core.pymonk.assets.maya.limbs.settings.limb_exceptions import \
    LimbModelError
from smks_core.pymonk.assets.maya.limbs.settings.tools import get_limb_settings
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (MultipleChildrenLimbsError,
                                         MissingBuildTypeAttributeError)
from smks_core.python.object_types import check_type

# Define a type variable that is bound to MayaLimbProperties or any subclass
MAYA_LIMB = TypeVar('MAYA_LIMB', bound='_MayaLimbHierarchyManager')


class _MayaLimbHierarchyManager(MayaLimb):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """
    def __init__(self):
        super().__init__()
        self._model = None
        self._LIMB_TYPE: Type[MAYA_LIMB] = self.__class__

    def _init_from_model(self):
        model = self.model
        if not model:
            raise LimbModelError(f'Expected a MayaLimbModel, got: {model}.')

        try:
            build_type = self.type
            limb_label = self.limb_label
            # build_type = cmds.getAttr(f'{model}.{Ar.BUILD_TYPE}')
            # limb_label = cmds.getAttr(f'{model}.otherType')
            self.limb_settings = get_limb_settings(build_type=build_type,
                                                   limb_label=limb_label)
        except ValueError as e:
            LOGGER.error(f'{e}')

            raise MissingBuildTypeAttributeError(f'{e}')

    @property
    def model(self):
        return self._model

    @model.setter
    def model(self, model: MayaLimbModel):
        self._model = model
        self._init_from_model()

    def get_parent_model(self) -> Optional[MayaLimbModel]:
        model = self.model
        _type = self._LIMB_MODEL_TYPE

        if not isinstance(model, _type):
            raise TypeError(f'Expected a models of type: {_type}, got: {model} '
                            f'of type: {type(model)}.')

        parent_relatives = cmds.listRelatives(str(model), type='transform',
                                              p=True)
        if parent_relatives:
            parent_models = [parent for parent in parent_relatives if
                             is_limb_model(parent)]
            if len(parent_models) == 1:
                return parent_models[0]
            elif len(parent_models) > 1:
                raise IndexError(f'Expected only one parent models for '
                                 f'{model}, got {parent_models}.')

        # Return None explicitly if no valid parent models are found
        return None

    def _recursively_get_root_limb(self, limb) -> MAYA_LIMB:
        """

        Args:
            limb:

        Returns:
            highest limbs of type root of the chain (Bottom-up method).
        """
        assert isinstance(limb, self._LIMB_TYPE), (
            f'Expected a limb of type {self._LIMB_TYPE}, got : {type(limb)}.')
        if limb.is_root:
            return limb
        return self._recursively_get_root_limb(limb.parent)

    def get_child_of_types(self, limb_types: List[str]) -> MAYA_LIMB:
        children_of_type = []
        for limb_type in limb_types:
            child_of_type = self.get_child_of_type(limb_type)
            if child_of_type:
                children_of_type.append(child_of_type)
        amount = len(children_of_type)
        if amount == 1:
            return children_of_type[0]
        raise MultipleChildrenLimbsError(f'Expected a single child of types: '
                                         f'{limb_types}, got: '
                                         f'{children_of_type}.')

    def get_child_of_type(self, limb_type: str) -> Optional[MAYA_LIMB]:
        children_of_type = self.get_children_of_type(limb_type, recursive=True)
        amount = len(children_of_type)
        if not amount:
            return None
        if amount == 1:
            return children_of_type[0]
        raise MultipleChildrenLimbsError(f'Expected a single child of type: '
                                         f'{limb_type}, got: '
                                         f'{children_of_type}.')

    def get_children_of_type(self, limb_type,
                             recursive: bool=False) -> List[MAYA_LIMB]:

        children = self.children
        children_of_type = [_ for _ in children if _.type == limb_type]
        if children_of_type:
            return children_of_type
        if recursive:
            for child in children:
                children_of_type += child.get_children_of_type(
                        limb_type, recursive=recursive)
            return children_of_type

    def _get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.model))

    def recursive_get_sum(self):
        """
        Recursive function that loops onto itself to ask every limbs and all
        of their children to return the sum of all nested children.
        """
        children = self.children
        sum_children = 0
        if children:
            # Change the recursive calls to get the sum of all children
            sum_children = sum(len(child._get_models_children())
                               for child in children)
            assert isinstance(sum_children, int)
            LOGGER.info(f'sum_children: {sum_children}')
        return sum_children + 1

    @property
    def parent(self) -> Optional[MAYA_LIMB]:
        parent_model = self.get_parent_model()
        if parent_model is None:
            return
        parent_limb = self._LIMB_TYPE(parent_model)
        return parent_limb

    @property
    def type(self) -> Optional[str]:
        if self.model is None:
            return None
        build_type = f'{self.model}.{Ar.BUILD_TYPE}'
        value = cmds.getAttr(build_type)
        check_type(value, str, 'core_name')
        return value

    @property
    def limb_label(self):
        return self.model.otherType.get()

    @property
    def is_root(self) -> bool:
        return all([self.parent is None, self.type == PymonkEnum.ROOT])

    @property
    def root(self) -> MAYA_LIMB:
        """
        Returns:
            root maya limbs
        """
        return self._recursively_get_root_limb(self)

    @property
    def children(self) -> Tuple[MAYA_LIMB, ...]:
        children = self._get_models_children()
        return tuple(self._LIMB_TYPE(model_child) for model_child in children)
