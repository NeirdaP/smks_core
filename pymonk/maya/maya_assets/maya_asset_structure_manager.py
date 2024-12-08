from collections import OrderedDict
from typing import Dict, Optional, Tuple

from smks_core.logging import LOGGER
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import ExistingAssetStructureError
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_default_limb_settings
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import get_maya_limb
from smks_core.pymonk.maya.maya_limbs.maya_limb_type_registry import \
    get_limb_type_from_limb_model
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


class MayaAssetStructureManager(object):
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def __init__(self, root: Limb):
        super().__init__()
        self._root = root

    @property
    def root(self):
        return self._root

    @classmethod
    def _recursive_get_highest_index(cls, limb: Limb, indent=0) -> int:
        """
        Return the highest index among limbs and its children's global index
        value.
        Args:
            limb: pymel limbs
            indent: logging indentation value

        Returns:
            the highest global_index found in limbs and all of its children.
        """
        global_index = limb.global_index
        indexes = [global_index, ]
        for child in limb.children:
            indexes.append(cls._recursive_get_highest_index(child,
                                                            indent=indent + 1))
        return max(indexes)

    def _get_max_global_index(self):
        max_global_index = self._recursive_get_highest_index(self.root)
        return max_global_index

    def get_next_global_index(self):
        root = self.root
        if root:
            children = root.model.get_children(ad=True)
            min_global_index = len(children)
            max_global_index = self._get_max_global_index()
            if max_global_index < min_global_index:
                raise IndexError(f'Expected a minimum global index of '
                                 f'{min_global_index}, got {max_global_index}')
            next_global_index = max_global_index + 1
            return next_global_index
        else:
            return 0

    def add_child_limb(self,
                       parent: MayaLimb,
                       limb_settings: LimbSettings=None,
                       position: Tuple[float, float,float]=None) -> MayaLimb:
        """
        Store the next available global index value inside given
        limb_settings and add a new child limb to the given parent
        Args:
            parent: MayaLimb
            limb_settings:
            position: 

        Returns:
            Newly created MayaLimb instance.
        """
        print(limb_settings.global_index)
        limb_settings.global_index = self.get_next_global_index()
        # new_limb = self._LIMB_TYPE(limb_settings=limb_settings,
        #                            parent=parent_limb, position=position)

        # limb_model = self.get_new_or_existing_limb_model(limb_model_name)
        # LOGGER.info(f'limb_model: {limb_model}')
        limb = get_maya_limb(limb_model=None,
                             build_type=None,
                             limb_label=None,
                             asset_name=None,
                             limb_settings=limb_settings,
                             parent=parent,
                             position=position,
                             naming_convention_name=None)
        limb.progress.run_progress_handlers()
        return limb

    @staticmethod
    def get_limb_settings(build_type: str,
                          global_index: Optional[int]=None) -> LimbSettings:
        """
        Args:
            build_type: limb build_type name string
            global_index: optional global index integer (for creation mostly)

        Returns:
            BaseLimb instance, based on given limb_type name.
        """
        limb_settings = get_default_limb_settings(build_type)
        if global_index is not None:
            limb_settings.global_index = global_index
        LOGGER.info(f'limb_settings: {limb_settings}')
        return limb_settings

    def add_recursive_children_limbs(self, limb: Limb, hierarchy_dict: Dict):
        """
        Recursively add children based on given children_structure_dict of
        child_limb_types.
        Args:
            hierarchy_dict: dict describing each children limb_type as a
            key, and a list of dict for grand children
            {'child_type': [{'grand_child_type': []}]}
            limb:

        Raises:
            ExistingAssetStructureError: if limb has children.
            TypeError: if :
                - given children_structure_dict is not a dict
                - child_limb_type key of children_structure_dict is not a
                string
                - grand_children_dicts_list value of children_structure_dict is
                not a list.
        """
        if limb.children:
            raise ExistingAssetStructureError(
                    f'Asset structures can only be applied to a single root '
                    f'limb. Current limb {limb} already has '
                    f'{len(limb.children)} limbs. Please delete them all '
                    f'before applying asset structure to a limb.')
        check_type(hierarchy_dict, (dict, OrderedDict),
                   'hierarchy_dict')
        children_limbs_list = hierarchy_dict.get(self._CHILDREN_KEY)
        side = hierarchy_dict.get('side')

        if not isinstance(children_limbs_list, list):
            raise TypeError(f'Expected a children_limbs_list of type {list}, '
                            f'got {type(children_limbs_list)}.')

        for child_structure_dict in children_limbs_list:
            if not isinstance(child_structure_dict, dict):
                raise TypeError(f'Expected a child_structure_dict of type'
                                f' {dict}, got {type(child_structure_dict)}.')
            for child_limb_type, child_limb_dict in child_structure_dict.items():
                limb_creation_dict = child_limb_dict.copy()
                limb_creation_dict.pop(self._CHILDREN_KEY)

                child_limb_settings = self.get_limb_settings(child_limb_type)
                child_limb_settings.set_config(limb_creation_dict)

                child = self.add_child_limb(limb, child_limb_settings)
                # method recursively runs itself
                self.add_recursive_children_limbs(child, child_limb_dict)
