from smks_core.logging import LOGGER

from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_connection_manager \
    import MayaLimbConnectionManager
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_exceptions \
    import MayaLimbModelTypeError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as Ae
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    PymelLimbMultiAttributeError
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaLimbProperties(MayaLimbConnectionManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

    def __init__(self, model=None, limb_settings=None, parent=None):
        super(MayaLimbProperties, self).__init__(model=model,
                                                 limb_settings=limb_settings,
                                                 parent=parent)

    @property
    def naming_convention_name(self):
        return self.model.naming_convention_name.get()

    @property
    def naming_convention(self):
        return get_convention(self.naming_convention_name)

    @property
    def followers(self):
        try:
            return self.get_connected_elements(Ae.FOLLOWERS)
        except PymelLimbMultiAttributeError as e:
            return []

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

    @property
    def guides(self):
        return self.model.get_connected_elements(Ae.GUIDES)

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
