from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_rig_manager import \
    MayaLimbRigManager
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import (
    AttributesEnum as Ae)

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import (
    PymelLimbMultiAttributeError, MissingPymelLimbAttributeError)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymonk_maya_controller import (
    PymonkMayaController)
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings


class MayaLimb(MayaLimbRigManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

    @staticmethod
    def get_limb_settings(limb_type, global_index=None) -> LimbSettings:
        """
        :param limb_type: limb_type name string
        :type limb_type: str
        :param global_index: global index integer
        :type global_index: None, int
        :return: BaseLimb instance, based on given limb_type name
        :rtype: AbstractLimb
        """
        limb_settings = LimbSettingsManager.get_from_name(limb_type)
        LOGGER.debug(f'settings.side: {limb_settings.side}')
        if limb_settings is None:
            raise TypeError(
                'Expected a valid limb_type string ({}), got {}'.format(
                    LimbSettingsManager.get_names(), limb_type))
        if global_index is not None:
            limb_settings.global_index = global_index
        return limb_settings

    @classmethod
    def _get_ik_leader_recursive(cls, limb):
        """
        Recursively seek, bottom up, and return the top ik chain leader limbs or
        ik attribute which is identified as the first MayaLimbModel with a True,
        add_ik attribute value, and a parent with a False add_ik attribute
        value.
        :param limb: pymel_limbs instance
        :type limb: PymelLimb
        :return: leader_limb
        :rtype: MayaLimb
        """
        parent_limb = limb.parent
        if not parent_limb.add_ik and limb.add_ik:
            return limb
        else:
            return cls._get_ik_leader_recursive(parent_limb)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.maya_controller = PymonkMayaController()

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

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

    def is_followed_by(self, potential_follower):
        """
        Return True if self is a follower of given potential_follower, or False.
        :param potential_follower:
        :type potential_follower: maya node.
        :return: True if self is a follower of given potential_follower or
        False.
        :rtype: bool
        """
        try:
            if potential_follower in self.followers:
                LOGGER.debug(f'Limb {potential_follower} is a follower of limb '
                             f'{self}.')
                return True
            return False
        except PymelLimbMultiAttributeError as e:
            LOGGER.debug(str(e))
            return False

    @property
    def recursive_child_anims(self):
        recursive_anims = self.anims
        children = self.children
        if not children:
            return recursive_anims
        else:
            for child in children:
                recursive_anims += child.recursive_child_anims
            return recursive_anims

    @property
    def is_followed(self):
        return self.is_followed_by(self.parent)

    @property
    def ik_leader(self):
        return self._get_ik_leader_recursive(self)

    def get_user_settings_attributes_dict(self):
        """
        Get a dict with the names of every settable attribute of a
        PymelLimb as keys, and either their current corresponding value if not
        None, or their default value from self.settings.
        :return: dict of every settable attribute of self.pymel_limb
        :rtype: dict
        """
        user_setting_dict = {}
        for attribute_model in Ae.USER_SETTINGS:
            value = self.get_attribute_or_default_value(attribute_model)
            user_setting_dict[attribute_model] = value
        return user_setting_dict

    # def guide_joints_grp(self):
    #     """
    #     root only
    #     :return: single maya node connected to the guides_grp attribute
    #     :rtype: Pymel Maya Node
    #     """
    #     return self.root.pymel_limb.get_connected_element(ae.GUIDE_JOINTS_GRP)
    #
    # def guide_helpers_grp(self):
    #     """
    #     root only
    #     :return: single maya node connected to the guides_grp attribute
    #     :rtype: Pymel Maya Node
    #     """
    #     return self.root.pymel_limb.get_connected_element(ae.GUIDE_HELPERS_GRP)

    def add_child_of_type(self, limb_settings):
        return self.__class__(model=None, limb_settings=limb_settings,
                              parent=self)

    def get_guides_for_placement(self):
        """
        Return guides in a specific order for placement accuracy (base needs
        to be placed first, then tip, then up, so that split guide can
        finally be placed on the proper plane).
        :return: list containing base_guide, tip_guide, up_guide and
        split_guides if any.
        :rtype: list
        """
        return [self.base_guide, self.tip_guide,
                self.up_guide] + self.split_guides

    def set_level_of_detail(self, level):
        """
        Set the level of detail for the display attributes of the current limb.

        Args:
            level: The level of detail.

        Returns:
            None.

        Raises:
            ValueError: If the level is not between 1 and 3.
        """
        assert -1 < level < 3, f'Expected a level of 1, 2 or 3, got: {level}.'
        all_lod_attributes = (Ae.LEADERS_DISPLAY, Ae.FOLLOWERS_DISPLAY)
        visible_attributes = ((None, ),
                              (Ae.LEADERS_DISPLAY, ),
                              all_lod_attributes)[level]
        for attribute_name in all_lod_attributes:
            try:
                attribute = self.get_attribute(attribute_name)
                attribute.set(attribute_name in visible_attributes)
            except MissingPymelLimbAttributeError:
                pass
