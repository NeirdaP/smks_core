from smks_core.logging import LOGGER
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_exceptions \
    import MayaLimbModelTypeError
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_connection_manager \
    import MayaLimbConnectionManager
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as ae


class MayaLimb(MayaLimbConnectionManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """
    def __init__(self, model=None, limb_settings=None):
        super(MayaLimb, self).__init__(model=model,
                                       limb_settings=limb_settings)

    @property
    def parent_limb(self):
        if self.model is None:
            return None
        parent_node = self.model.getParent()
        try:
            return MayaLimb(model=parent_node)
        except MayaLimbModelTypeError as e:
            LOGGER.warning(str(e))
            return None

    @property
    def type(self):
        if self.model is None:
            return None
        LOGGER.debug(f'Getting type from self: {self}...')
        LOGGER.debug(f'self.model: {self.model}')
        return self.model.otherType.get()

    @property
    def increment(self):
        return self.model.increment.get()

    @property
    def label(self):
        core_name = self.model.otherType.get()
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def root(self):
        """
        :return: root maya limbs
        :rtype: MayaLimb
        """
        return self.recursively_get_root_limb(self)

    @property
    def naming_convention_name(self):
        return self.model.naming_convention_name.get()

    @property
    def naming_convention(self):
        return get_convention(self.naming_convention_name)

    def get_user_settings_attributes_dict(self):
        """
        Get a dict with the names of every settable attribute of a
        PymelLimb as keys, and either their current corresponding value if not
        None, or their default value from self.limb_settings.
        :return: dict of every settable attribute of self.pymel_limb
        :rtype: dict
        """
        user_setting_dict = {}
        for attribute_model in ae.USER_SETTINGS:
            value = self.get_attribute_or_default_value(attribute_model)
            user_setting_dict[attribute_model] = value
        return user_setting_dict

    @property
    def tip_joint(self):
        return self.root.model.get_connected_element(ae.TIP_JOINT)

    @property
    def guides_grp(self):
        return self.root.model.get_connected_element(ae.GUIDES_GRP)

    def up_guide(self):
        return self.get_connected_element(ae.UP_GUIDE)

    @property
    def tip_guide(self):
        return self.get_connected_element(ae.TIP_GUIDE)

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

    @property
    def guides(self):
        return self.model.get_connected_elements(ae.GUIDES)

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
