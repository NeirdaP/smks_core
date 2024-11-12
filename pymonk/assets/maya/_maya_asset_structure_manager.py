from collections import OrderedDict
from typing import Dict

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)

from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


class _MayaAssetStructureManager(ExtendedMayaLimb):
    def __init__(self, model=None, limb_settings=None, name=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        if not model and not limb_settings:
            _limb_settings = self.get_limb_settings(PymonkEnum.ROOT,
                                                    global_index=0)
            LOGGER.info(f'_limb_settings: {_limb_settings}')
        else:
            _limb_settings = limb_settings
        if name:
            _limb_settings.asset_name = name
        super().__init__(model=model, limb_settings=_limb_settings,
                         naming_convention_name=naming_convention_name)
        self._LIMB_TYPE = ExtendedMayaLimb

    @classmethod
    def _recursive_get_highest_index(cls, limb, indent=0) -> int:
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
        max_global_index = self._recursive_get_highest_index(self)
        return max_global_index

    def _get_next_global_index(self):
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
                       parent_limb: ExtendedMayaLimb,
                       # limb_type: str=None, build_type: str=None,
                       limb_settings: LimbSettings=None,
                       position=None) -> ExtendedMayaLimb:
        """
        Store the next available global index value inside given
        limb_settings and add a new child limb to the given parent
        Args:
            parent_limb: MayaLimb
            limb_type:
            build_type:
            limb_settings:
            position: 

        Returns:
            Newly created MayaLimb instance.
        """
        # if not limb_settings:
        #     limb_settings = self.get_limb_settings(limb_type)
        #     LOGGER.info(f'limb_settings: {limb_settings}')
        print(limb_settings.global_index)
        limb_settings.global_index = self._get_next_global_index()
        new_limb = self._LIMB_TYPE(limb_settings=limb_settings,
                                   parent=parent_limb, position=position)
        self.run_progress_handlers()
        return new_limb

    def add_recursive_children_limbs(self, hierarchy_dict: Dict,
                                     limb: ExtendedMayaLimb):
        """
        Recursively add children based on given children_structure_dict of
        child_limb_types.
        Args:
            hierarchy_dict: dict describing each children limb_type as a
            key, and a list of dict for grand children
            {'child_type': [{'grand_child_type': []}]}
            limb:

        Raises:
            TypeError: if :
                - given children_structure_dict is not a dict
                - child_limb_type key of children_structure_dict is not a
                string
                - grand_children_dicts_list value of children_structure_dict is
                not a list.
        """
        if not isinstance(hierarchy_dict, (dict, OrderedDict)):
            raise TypeError(f'Expected {(dict, OrderedDict)}, got '
                            f'{type(hierarchy_dict)}.')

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
                self.add_recursive_children_limbs(child_limb_dict, child)
