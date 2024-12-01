from typing import TypeVar, Type, List, Optional

from maya import cmds

from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
from smks_core.pymonk.maya.maya_limb_model_tools import (
    is_limb_model, get_limb_model_children)

from smks_core.pymonk.exceptions import MultipleChildrenLimbsError
from smks_core.python.object_types import check_type

# Define a type variable that is bound to MayaLimbProperties or any subclass
MAYA_LIMB = TypeVar('MAYA_LIMB', bound='_MayaLimbHierarchyManager')


class MayaLimbHierarchyManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """
    def __init__(self, limb):
        super().__init__(limb)

        self._LIMB_TYPE: Type[MAYA_LIMB] = self.__class__

    @property
    def parent(self) -> Optional[Limb]:
        parent_model = self.get_parent_model()
        if parent_model is None:
            return
        parent_limb = self.__class__(parent_model)
        return parent_limb

    @property
    def children(self) -> Optional[List[Limb]]:
        children = []
        for child_limb_model_name in self.get_models_children():
            child_limb_model = MayaLimbModel(child_limb_model_name)
            child_limb = self.__class__(child_limb_model)
            children.append(child_limb)
        return children

    def _init_from_model(self):
        pass

    def get_parent_model(self) -> Optional[MayaLimbModel]:
        model = self.limb.model

        check_type(model, MayaLimbModel, 'model')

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
        children = self.limb.children
        children_of_type = [_ for _ in children if _.type == limb_type]
        if children_of_type:
            return children_of_type
        if recursive:
            for child in children:
                children_of_type += child.get_children_of_type(
                        limb_type, recursive=recursive)
            return children_of_type

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.limb.model))

    def _recursively_get_root_limb(self, limb: Limb) -> Limb:
        """

        Args:
            limb:

        Returns:
            highest limbs of type root of the chain (Bottom-up method).
        """
        check_type(limb, Limb, 'limb')
        if limb.is_root:
            return limb
        return self._recursively_get_root_limb(limb.parent)

    @property
    def root(self) -> MAYA_LIMB:
        """
        Returns:
            root maya limbs
        """
        return self._recursively_get_root_limb(self.limb)
