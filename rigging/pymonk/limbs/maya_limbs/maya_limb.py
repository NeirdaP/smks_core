import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_exceptions \
    import MayaLimbModelTypeError
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_connection_manager \
    import MayaLimbConnectionManager
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as Ae
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    PymelLimbMultiAttributeError
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaLimb(MayaLimbConnectionManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """
    def __init__(self, model=None, limb_settings=None, parent=None):
        super(MayaLimb, self).__init__(model=model,
                                       limb_settings=limb_settings,
                                       parent=parent)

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
    def naming_convention_name(self):
        return self.model.naming_convention_name.get()

    @property
    def naming_convention(self):
        return get_convention(self.naming_convention_name)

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

    @property
    def tip_joint(self):
        return self.root.model.get_connected_element(Ae.TIP_JOINT)

    @property
    def guides_grp(self):
        return self.root.model.get_connected_element(Ae.GUIDES_GRP)

    @property
    def up_guide(self):
        return self.get_connected_element(Ae.UP_GUIDE)

    @property
    def tip_guide(self):
        return self.get_connected_element(Ae.TIP_GUIDE)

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
        return self.model.get_connected_elements(Ae.GUIDES)

    def add_child_of_type(self, limb_settings):
        child_limb = MayaLimb(limb_settings=limb_settings, parent=self)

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

    @property
    def followers(self):
        try:
            return self.get_connected_elements(Ae.FOLLOWERS)
        except PymelLimbMultiAttributeError as e:
            return []

    def is_follower(self, potential_follower):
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
    def parent(self):
        parent_relatives = pm.listRelatives(self.model, type=MayaLimbModel,
                                            p=True)
        if not parent_relatives:
            return None
        if len(parent_relatives) > 1:
            raise IndexError(f'Expected only one parent relative for {self}, '
                             f'got {parent_relatives}')
        parent_model = parent_relatives[0]
        return MayaLimb(parent_model)

    @property
    def segments(self):
        return self.get_attribute_or_default_value(Ae.SEGMENTS)

    @property
    def graph_position(self):
        return self.get_attribute_or_default_value(Ae.GRAPH_POSITION)

    @property
    def graph_offset(self):
        return self.get_attribute_or_default_value(Ae.GRAPH_OFFSET)

    @property
    def graph_direction(self):
        return self.get_attribute_or_default_value(Ae.GRAPH_DIRECTION)

    @property
    def add_fk(self):
        return self.get_attribute_or_default_value(Ae.ADD_FK)

    @property
    def add_ik(self):
        return self.get_attribute_or_default_value(Ae.ADD_IK)

    @property
    def add_ribbon(self):
        return self.get_attribute_or_default_value(Ae.ADD_RIBBON)

    @property
    def add_ik_spline(self):
        return self.get_attribute_or_default_value(Ae.ADD_IK_SPLINE)

    @property
    def edge_color(self):
        edge_color = PymonkEnum.GREY
        if self.is_follower(self.parent):
            edge_color = PymonkEnum.YELLOW
        LOGGER.debug(f'Returning {edge_color}')
        return edge_color
