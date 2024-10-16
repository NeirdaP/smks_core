from typing import TypeVar, List

from smks_core.logging import LOGGER

from smks_core.pymonk.assets.maya.limbs._maya_limb_rig_builder_manager import (
    _MayaLimbRigBuilderManager)
from smks_core.pymonk.assets.maya.limbs.model.attributes import (
    AttributesEnum as Ae)

from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError,
                                         MissingLimbModelAttributeError)

from smks_core.pymonk.assets.maya.limbs.settings import LimbSettingsManager
from smks_core.python.math_tools import get_axis_from_vector

# Define a type variable that is bound to MayaLimbProperties or any subclass
MAYA_LIMB = TypeVar('MAYA_LIMB', bound='ExtendedMayaLimb')


class ExtendedMayaLimb(_MayaLimbRigBuilderManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

    @classmethod
    def _get_ik_leader_recursive(cls, limb) -> MAYA_LIMB:
        """
        Recursively seek, bottom up, and return the top ik chain leader limbs
        or ik attribute which is identified as the first MayaLimbModel with a
        True, add_ik attribute value, and a parent with a False add_ik
        attribute value.
        Args:
            limb: ExtendedMayaLimb instance.

        Returns:
            top ik chain leader limbs or ik attribute.

        """
        parent_limb = limb.parent
        if not parent_limb.add_ik and limb.add_ik:
            return limb
        else:
            return cls._get_ik_leader_recursive(parent_limb)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    def _init_from_model(self):
        assert self.model, f'Expected model got: {self.model}.'
        self.limb_settings = LimbSettingsManager.get_from_pymel_limb(
                self.model)

    # @property
    # def parent_limb(self):
    #     if self.model is None:
    #         return None
    #     parent_node = self.model.getParent()
    #     try:
    #         return MayaLimb(model=parent_node)
    #     except MayaLimbModelTypeError as e:
    #         LOGGER.warning(str(e))
    #         return None

    @property
    def aim_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]
        """
        return self.get_attribute_value(Ae.AIM_VECTOR)

    @property
    def aim_vector_name(self) -> str:
        """
        Returns: 'x', 'y', 'z', '-x', '-y', '-z'
        """
        return get_axis_from_vector(self.aim_vector)

    @property
    def abs_aim_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0] or [0, 0, 1]
        """
        return [abs(_) for _ in self.aim_vector]

    @property
    def abs_aim_vector_name(self) -> str:
        """
        Returns:
            'x', 'y', 'z'
        """
        return get_axis_from_vector(self.abs_aim_vector)

    @property
    def up_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]
        """
        return self.get_attribute_value(Ae.UP_VECTOR)

    @property
    def abs_up_vector(self) -> List[int]:
        """
        Returns:
            [1, 0, 0], [0, 1, 0] or [0, 0, 1]
        """
        return [abs(_) for _ in self.up_vector]

    def is_followed_by(self, potential_follower) -> bool:
        """
        Return True if self is a follower of given potential_follower, or
        False.
        Args:
            potential_follower:

        Returns:
            True if self is a follower of given potential_follower or False.
        """
        try:
            if potential_follower in self.followers:
                LOGGER.debug(f'Limb {potential_follower} is a follower of '
                             f'limb {self}.')
                return True
            return False
        except LimbModelMultiAttributeError as e:
            LOGGER.debug(str(e))
            return False

    @property
    def recursive_child_anims(self):
        recursive_anims = self.anims
        children = self.children
        if not children:
            return recursive_anims
        else:
            LOGGER.info(f'{self} has {len(children)} children.')
            for child in children:
                LOGGER.info(f'    - {child}')
                recursive_anims += child.recursive_child_anims
            return recursive_anims

    @property
    def is_followed(self):
        return self.is_followed_by(self.parent)

    @property
    def ik_leader(self):
        return self._get_ik_leader_recursive(self)

    def get_user_settings_attributes_dict(self, attributes=Ae.USER_SETTINGS):
        """
        Get a dict with the names of every settable attribute of a
        PymelLimb as keys, and either their current corresponding value if not
        None, or their default value from self.settings.
        :return: dict of every settable attribute of self.pymel_limb
        :rtype: dict
        """
        user_setting_dict = {}
        for attribute_model in attributes:
            value = self.get_attribute_or_default_value(attribute_model)
            user_setting_dict[attribute_model] = value
        return user_setting_dict

    def set_level_of_detail(self, level, recursive=False):
        """
        Set the level of detail for the display attributes of the current limb.

        Args:
            level: The level of detail.
            recursive (bool): recursion state

        Returns:
            None.

        Raises:
            ValueError: If the level is not between 1 and 3.
        """
        assert -1 < level < 3, f'Expected a level of 0, 1 or 2, got: {level}.'
        level_0_attributes = (None, )
        level_1_attributes = (Ae.BEND_ANIMS_DISPLAY,)
        level_2_attributes = (Ae.BEND_ANIMS_DISPLAY,
                              Ae.MICRO_ANIMS_DISPLAY)
        visible_attributes = (level_0_attributes, level_1_attributes,
                              level_2_attributes)[level]
        for attribute_name in level_2_attributes:
            try:
                attribute = self.get_attribute(attribute_name)
                state = attribute_name in visible_attributes
                attribute.set(state)
            except MissingLimbModelAttributeError as e:
                pass

        if recursive:
            for child in self.children:
                child.set_level_of_detail(level, recursive=recursive)

    def actorize_msh_grp(self, mode=None):
        """
        Find a RigBuilder holding an actorize_msn_grp attribute (usually a
        RootRigBuilder) and execute it as a method.
        """
        for builder in self.rig_builders:
            if hasattr(builder, 'actorize_msh_grp'):
                builder.actorize_msh_grp(mode=mode)

    def unactorize_msh_grp(self):
        for builder in self.rig_builders:
            if hasattr(builder, 'actorize_msh_grp'):
                builder.unactorize_msh_grp()

    def _connect_anims(self, anims, pymonk_type):
        for anim in anims:
            self.connect_multi_element(anim, pymonk_type)

    def connect_anims(self, anims, pymonk_type):
        self._connect_anims(anims, pymonk_type)
