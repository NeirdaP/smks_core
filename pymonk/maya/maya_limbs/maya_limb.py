from typing import List, Optional, Tuple

import pymel.core as pm
from pymel.core import PyNode, Attribute

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.sides import get_mirror_side_name
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.tools import add_model_attribute
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (MultipleChildrenLimbsError,
                                         FollowerCycleError, FollowerError,
                                         PymonkException, NoMirrorLimbError)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    get_limb_model_children, filter_limb_models, get_limb_models)
from smks_core.pymonk.maya.maya_limbs.maya_limb_sub_parts import (
    MayaLimbSubParts)
from smks_core.python.math_tools import get_symmetric_value, get_signed_value
from smks_core.python.object_types import check_type


class MayaLimb(MayaLimbSubParts):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """
    @staticmethod
    def get_element_plug_attribute(element: PyNode,
                                   plug_name: CustomAttribute) -> Attribute:
        """
        Args:
            element:
            plug_name:

        Returns:

        """
        assert isinstance(plug_name, CustomAttribute), (
            f'Expected an AttributeModel, got: {plug_name} '
            f'of type: {type(plug_name)}.')
        if isinstance(element, MayaLimbModel):
            limb = MayaLimb(element)
            plug_attr = limb.attribute.add(plug_name)
        else:
            element_locked = pm.lockNode(element, q=True, lock=True)
            if True in element_locked:
                pm.lockNode(element, lock=False)
            # element_plug_attribute = add_attr(element,
            #                                   plug_name.attribute_type,
            #                                   plug_name,
            #                                   **plug_name.get_kwargs())
            plug_attr = add_model_attribute(f'{element}', plug_name)
            if True in element_locked:
                pm.lockNode(element, lock=True)
        return plug_attr

    def __init__(self, maya_limb_model: MayaLimbModel):
        # check_type(maya_limb_model, MayaLimbModel, 'maya_limb_model')
        # if maya_limb_model in get_root_limb_models(ignore_referenced=False):
        #     raise RootTypeError(f'maya_limb_model: {maya_limb_model} is of '
        #                         f'type root. Please cast a MayaRootLimb '
        #                         f'instead.')
        super().__init__(maya_limb_model)

    @property
    def parent(self) -> Optional['MayaLimb']:
        parent_model = self.hierarchy.get_parent_model()
        if parent_model is None:
            return
        parent_limb = MayaLimb(parent_model)
        return parent_limb

    @parent.setter
    def parent(self, parent: 'MayaLimb'):
        self.hierarchy.set_parent(parent.model)

    @property
    def root(self) -> 'MayaLimb':
        """
        Returns:
            root maya limbs
        """
        return self._recursively_get_root_limb(self)

    @property
    def children_maya_limb_models(self) -> List[MayaLimbModel]:
        model_children = self.get_models_children()
        LOGGER.info(f'model_children: {model_children}')
        children_maya_limb_models = list(map(MayaLimbModel,
                                             self.get_models_children()))
        LOGGER.info(f'children_maya_limb_models: {children_maya_limb_models}')
        if model_children and not children_maya_limb_models:
            raise PymonkException(f'Expected {len(model_children)}, '
                                  f'got: {len(children_maya_limb_models)}.')
        return children_maya_limb_models


    @property
    def children(self) -> Optional[List['MayaLimb']]:
        children = [MayaLimb(_) for _ in self.children_maya_limb_models]
        LOGGER.info(f'children: {children}')
        return children

    @property
    def followers(self) -> List['MayaLimb']:
        return list(map(MayaLimb, self.follower_models))

    @property
    def leader(self) -> Optional['MayaLimb']:
        leader_model = self.leader_model
        if leader_model:
            return MayaLimb(leader_model)
        return None

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.model))

    def get_children(self, recursive: bool=False) -> List['MayaLimb']:
        """
        Allow to recursively query children and return an aggregated list.
        Args:
            recursive: Set to True to return a List of  aggregated descendants.

        Returns:
            List of children, or aggregated descendants if recursive is True.
        """
        children = self.children
        if not recursive:
            return children
        if children:
            for child in children:
                children += child.get_children(recursive=recursive)
        return children

    def get_first_parent_limb_of_type(self, sought_type: str,
                                      recursive: bool=True) -> 'MayaLimb':
        """
        Return the first pymel_limbs instance of sought_type (assuming there
        is one.)
        Args:
            sought_type: build type name.
            recursive: defaults to True.

        Returns:
            MayaLimb instance
        """
        if self.build_type == sought_type:
            return self
        if recursive:
            return self.parent.get_first_parent_limb_of_type(
                    sought_type, recursive=recursive)

    def _recursively_get_root_limb(self, limb: 'MayaLimb') -> 'MayaLimb':
        """

        Args:
            limb:

        Returns:
            highest limbs of type root of the chain (Bottom-up method).
        """
        check_type(limb, MayaLimb, 'limb')
        if limb.is_root:
            return limb
        return self._recursively_get_root_limb(limb.parent)

    def get_child_of_types(self, limb_types: List[str]) -> 'MayaLimb':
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

    def get_child_of_type(self, limb_type: str) -> Optional['MayaLimb']:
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
                             recursive: bool=False) -> List['MayaLimb']:
        children = self.children
        children_of_type = [_ for _ in children if _.type == limb_type]
        if children_of_type:
            return children_of_type
        if recursive:
            for child in children:
                children_of_type += child.get_children_of_type(
                        limb_type, recursive=recursive)
            return children_of_type

    @unlock_model
    def add_follower(self, follower):
        """
        Args:
            follower:

        Returns:

        Raises:
            TypeError: if given follower is not a PymelLimb.
            FollowerError: if self is already a follower or follower, or if
            follower is already a follower of self
        """
        if follower.model in self.follower_models:
            raise FollowerError(f'Limb {follower} is already a follower of '
                                f'{self}.')
        elif self.model in follower.follower_models:
            raise FollowerCycleError(f'Limb {self} is already a follower of '
                                     f'{follower}.')
        self.elements.connect.multi(follower.model,
                                    AttributeRegistry.FOLLOWERS,
                                    plug_name=AttributeRegistry.FOLLOWER_PLUG)

    def is_followed_by(self, limb: 'MayaLimb') -> bool:
        """
        Args:
            limb: Limb instance

        Returns:
            True if limb follows self, or False.
        """
        return f'{limb.model}' in self.follower_names

    @property
    def is_followed(self) -> bool:
        parent = self.parent
        if parent:
            return self.is_followed_by(parent)
        return False

    @property
    def edge_color(self) -> str:
        if self.is_followed:
            return PymonkEnum.YELLOW
        return PymonkEnum.GREY

    def symmetries(self, mirror_limb: 'MayaLimb',
                   mirror_vector: Tuple[int, int, int] = None):
        """
        Set self SYMMETRIC_ATTRIBUTES values the same as given pymel_limbs, but
        negated through the mirror_vector.
        Args:
            mirror_limb: symmetries self's attributes from given mirror_limb
            mirror_vector: mirror vector to negate coordinates from.
            Default is: (-1, 1, 1).

        Returns:

        """
        if mirror_vector is None:
            mirror_vector = (-1, 1, 1)

        for attr_list, method, kwargs in [
            (AttributeRegistry.SYMMETRIC_ATTRIBUTES, get_symmetric_value,
             {'mirror_vector': mirror_vector}),
            (AttributeRegistry.SIGNED_ATTRIBUTES, get_signed_value, {})]:
            for attr in attr_list:
                source_value = mirror_limb.attribute.get_value(attr)
                kwargs['source_value'] = source_value
                destination_value = method(**kwargs)
                try:
                    # self.model.set_locked_attribute(attr, destination_value)
                    # self.set_attribute(attr, destination_value)
                    self.attribute.set(attr, destination_value)
                except RuntimeError as e:
                    LOGGER.warning(str(e))

    def get_mirror_limb(self, ignore_increment: bool = False) -> 'MayaLimb':
        """
        Return a limb with the same type and increment as self, but the
        opposite side. If given pymel limbs is center sided, returns None.
        Args:
            ignore_increment: True if increment should match of False.

        Returns:
            mirror pymel limb instance.
        Raises:
            NoMirrorLimbError: if no mirror LimbModel could be found.
            IndexError: if more than 1 mirror LimbModel has been found.
        """
        LOGGER.info(f'Getting mirror_limb from: {self}...')

        mirror_limb_models = filter_limb_models(
                limb_models=get_limb_models(),
                limb_label=self.limb_label,
                build_type=self.build_type,
                side=get_mirror_side_name(self.side),
                increment=None if ignore_increment else self.increment,
                namespace=self.namespace)
        LOGGER.info(f'mirror_limb_models: {mirror_limb_models}')

        mirror_limbs = list(map(MayaLimb, mirror_limb_models))
        LOGGER.info(f'mirror_limbs: {mirror_limbs}')
        if not mirror_limbs:
            raise NoMirrorLimbError(f'Could not find any mirror limb from '
                                    f'{self}.')
        if len(mirror_limbs) > 1:
            raise IndexError(f'Expected only 1 mirror limb, got '
                             f'{len(mirror_limbs)}.')
        mirror_child = mirror_limbs[0]
        return mirror_child

    def get_mirror_parent(self) -> 'MayaLimb':
        """
        Args:

        Returns:
            Mirror PymelLimb with similar attribute settings but opposite side.
        """
        parent = self.parent
        if parent.is_sided:
            try:
                return parent.get_mirror_limb()
            except NoMirrorLimbError as e:
                LOGGER.warning(str(e))
                return parent.get_mirror_limb(ignore_increment=True)
        else:
            return self

    def get_user_settings_attributes_dict(
            self, attributes=AttributeRegistry.USER_SETTINGS):
        """
        Get a dict with the names of every settable attribute of a
        PymelLimb as keys, and either their current corresponding value if not
        None, or their default value from self.settings.
        :return: dict of every settable attribute of self.pymel_limb
        :rtype: dict
        """
        user_setting_dict = {}
        for attribute_model in attributes:
            LOGGER.info(f'getting value from attribute: {attribute_model}')
            value = self.attribute.get_value_or_default(attribute_model)
            LOGGER.info(f'value: {value}')
            user_setting_dict[attribute_model] = value
        return user_setting_dict
