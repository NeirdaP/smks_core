from smks_core.logging import LOGGER

from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_connection_manager \
    import MayaLimbConnectionManager
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_exceptions \
    import MayaLimbModelTypeError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as Ae
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    PymelLimbMultiAttributeError, MissingPymelLimbAttributeError, \
    BaseGuideError, TipGuideError, UpGuideError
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

    #  __          __   ___  __
    # / _` |  | | |  \ |__  /__`
    # \__> \__/ | |__/ |___ .__/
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
    def base_guide(self):
        try:
            base_guide = self.model.get_connected_element(Ae.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
            LOGGER.info('Raising BaseGuideError...')
            raise BaseGuideError(str(e))

    @property
    def split_guides(self):
        base_guide = self.base_guide
        try:
            tip_guide = self.tip_guide
        except TipGuideError as e:
            LOGGER.warning(str(e))
            tip_guide = None
        try:
            up_guide = self.up_guide
        except UpGuideError as e:
            LOGGER.warning(str(e))
            up_guide = None

        return [guide for guide in self.guides
                if guide not in (base_guide, tip_guide, up_guide)]

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def tip_joint(self):
        return self.root.model.get_connected_element(Ae.TIP_JOINT)
