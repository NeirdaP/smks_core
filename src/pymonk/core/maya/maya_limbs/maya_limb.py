from typing import List, Optional, Dict

from pymel.core.nodetypes import Joint, Transform

from smks_core.src.logging import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.attributes.attribute_types import (Short2Attr,
                                                                 Double3Attr,
                                                                 Short3Attr)

from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.exceptions.limbs.limb import (
    MultipleChildrenLimbsError, FollowerError, FollowerCycleError)

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    get_limb_model_children)
from smks_core.src.pymonk.core.maya.maya_limb_models.get import (
    get_maya_limb_model)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_sub_parts import (
    MayaLimbSubParts)

from smks_core.src.python.maths.tools import (get_signed_value)
from smks_core.src.python.maths.vectors.data_formats import Vector3, Vector2
from smks_core.src.python.maths.vectors.utils import get_symmetric_value


class MayaLimb(MayaLimbSubParts):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """
    def __init__(self, maya_limb_model: MayaLimbModel):
        super().__init__(maya_limb_model)

    @property
    def children_maya_limb_models(self) -> List[MayaLimbModel]:
        model_children = self.get_models_children()
        children_maya_limb_models = [get_maya_limb_model(_) for _ in
                                     model_children]
        if model_children and not children_maya_limb_models:
            raise PymonkException(f'Expected {len(model_children)}, '
                                  f'got: {len(children_maya_limb_models)}.')
        return children_maya_limb_models

    @property
    def user_settings_attributes(self):
        return LimbAttribute.USER_SETTINGS

    @property
    def left_handed_guide_joints_parent(self):
        if not self.is_valid_left_handed:
            return None
        return self.guide_joints[-1]

    # @property
    # def children(self):
    #     return [get_maya_limb_from_model(_)
    #             for _ in self.children_maya_limb_models]
    #
    # @property
    # def followers(self):
    #     return [get_maya_limb_from_model(_) for _ in self.follower_models]
    #
    # @property
    # def leader(self):
    #     leader_model = self.leader_model
    #     if not leader_model:
    #         return None
    #     return get_maya_limb_from_model(leader_model)

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.model))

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
    def add_follower(self, follower: 'MayaLimb'):
        """
        Args:
            follower:

        Returns:

        Raises:
            TypeError: if given follower is not a PymelLimb.
            FollowerError: if self is already a follower or follower, or if
            follower is already a follower of self
        """
        LOGGER.info(f'Adding {follower} as a follower of {self}...')
        if f'{follower.model}' in self.follower_names:
            raise FollowerError(f'Limb {follower} is already a follower of '
                                f'{self}.')
        elif f'{self.model}' in follower.follower_names:
            raise FollowerCycleError(f'Limb {self} is already a follower of '
                                     f'{follower}.')

        LOGGER.info(f'self.model: {self.model}')
        LOGGER.info(f'follower.model: {follower.model}')
        if f'{self.model}' == f'{follower.model}':
            raise FollowerError(f'Cannot declare {follower} as {self}\'s '
                                f'follower.')
        self.elements.connect.multi(follower.model,
                                    LimbAttribute.FOLLOWERS,
                                    plug_name=LimbAttribute.LEADER)

    def is_valid_for_mirror(self, from_side: SideName.LEFT) -> bool:
        LOGGER.info(f'from_side: {from_side}')
        valid = self.is_sided and self.side == from_side or self.is_three_sided
        if not valid:
            LOGGER.info(f'Limb {self} is not valid for mirror.')
        return valid

    def get_guides_from_side(self, side=SideName.LEFT) -> List[Transform]:
        return [_ for _ in self.guides if
                self.naming_convention.name_is_of_side(f'{_}', side)]

    def get_guide_joints_from_side(self, side=SideName.LEFT) -> List[Joint]:
        return [_ for _ in self.guide_joints
                if self.naming_convention.name_is_of_side(f'{_}', side)]

    def symmetries(self, mirror_limb: 'MayaLimb',
                   mirror_vector: Vector3 = MIRROR_VECTOR):
        """
        Set self SYMMETRIC_ATTRIBUTES values the same as given pymel_limbs, but
        negated through the mirror_vector.
        Args:
            mirror_limb: symmetries self's attributes from given mirror_limb
            mirror_vector: mirror vector to negate coordinates from.
            Default is: (-1, 1, 1).

        Returns:

        """
        for attr_list, method, kwargs in [
            (LimbAttribute.SYMMETRIC_ATTRIBUTES, get_symmetric_value,
             {'mirror_vector': mirror_vector}),
            (LimbAttribute.SIGNED_ATTRIBUTES, get_signed_value, {})]:
            for attr in attr_list:
                source_value = mirror_limb.attribute.get_value(attr)
                if isinstance(attr, Short2Attr):
                    source_value = Vector2(*source_value)
                elif isinstance(attr, (Short3Attr, Double3Attr)):
                    source_value = Vector3(*source_value)

                kwargs['source_value'] = source_value
                destination_value = method(**kwargs)
                try:
                    # self.model.set_locked_attribute(attr, destination_value)
                    # self.set_attribute(attr, destination_value)
                    self.attribute.set(attr, destination_value)
                except RuntimeError as e:
                    LOGGER.warning(str(e))

    def get_user_settings_attributes_dict(self, attributes=None) -> Dict:
        """
        Get a dict with the names of every settable attribute of a
        PymelLimb as keys, and either their current corresponding value if not
        None, or their default value from self.settings.
        Args:
            attributes:

        Returns:
            dict of every settable attribute of self.pymel_limb
        """
        if attributes is None:
            attributes = self.user_settings_attributes

        user_setting_dict = {}
        for attribute_model in attributes:
            value = self.attribute.get_value_or_default(attribute_model)
            user_setting_dict[attribute_model] = value
        return user_setting_dict
