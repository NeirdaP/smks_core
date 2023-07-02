import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_exceptions \
    import PymelLimbTypeError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb \
    import PymelLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_connection_manager \
    import MayaLimbConnectionManager
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.attribute_model \
    import AttributeModel
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as ae
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import MissingPymelLimbAttributeError, \
    PymelLimbMultiAttributeError


class MayaLimb(MayaLimbConnectionManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """
    def __init__(self, pymel_limb):
        super(MayaLimb, self).__init__(pymel_limb)

    @property
    def pymel_limb(self):
        LOGGER.debug(f'Getting pymel_limb from self: {self}...')
        return self._pymel_limb

    @pymel_limb.setter
    def pymel_limb(self, item):
        if not isinstance(item, PymelLimb):
            raise PymelLimbTypeError(f'Expected a PymelLimb, got: {item} of '
                                     f'type {type(item)}.')
        self._pymel_limb = item

    @property
    def parent_limb(self):
        if self.pymel_limb is None:
            return None
        parent_node = self.pymel_limb.getParent()
        try:
            return MayaLimb(parent_node)
        except PymelLimbTypeError as e:
            LOGGER.warning(str(e))
            return None

    @property
    def type(self):
        if self.pymel_limb is None:
            return None
        LOGGER.debug(f'Getting type from self: {self}...')
        LOGGER.debug(f'self._pymel_limb: {self.pymel_limb}')
        return self.pymel_limb.otherType.get()

    @property
    def increment(self):
        return self.pymel_limb.increment.get()

    @property
    def label(self):
        core_name = self.pymel_limb.otherType.get()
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
        return self.pymel_limb.naming_convention_name.get()

    @property
    def naming_convention(self):
        return get_convention(self.naming_convention_name)

    @staticmethod
    def get_any_attribute(node, attribute_name):
        """
        :param node: maya node
        :type node:
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: Pymel Attribute
        :rtype: pm.Attribute
        """
        return pm.Attribute(f'{node}.{attribute_name}')

    def get_attribute_value(self, attribute_model):
        assert(isinstance(attribute_model, AttributeModel)), \
            f'Expected an AttributeModel, got: {attribute_model} (type: ' \
            f'{type(attribute_model)})'
        if attribute_model == ae.SIDE:
            return self.pymel_limb.get_side_name()
        else:
            attribute = self.get_attribute(attribute_model)
            return attribute.get()

    def get_attribute_or_default_value(self, attribute_model):
        """
        Get the attribute's value from the PymelLimb, unless the attribute is
        missing, in which case the default value from LimbSettings will be
        returned.
        :param attribute_model: attribute model instance.
        :type attribute_model: AttributeModel
        :return: value
        :rtype: Any
        """
        try:
            return self.get_attribute_value(attribute_model)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(f'{str(e)}. Adding it as a new attribute '
                           f'to {self.pymel_limb}...')
            self.add_limb_attribute(attribute_model)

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

    def get_connected_elements(self, attribute_name):
        """
        :param attribute_name: attribute name to search connections from
        :type attribute_name: str
        :return: all connections from given attribute or None
        :rtype: list
        :raises:
            PymelLimbAttributeError: if self has no attribute named like
            attribute_name's value.
            PymelLimbMultiAttributeError: if no connection is found from given
            attribute.
        """
        LOGGER.debug(f'Getting connected_elements from '
                     f'{self.pymel_limb}.{attribute_name}...')
        try:
            attribute = self.get_attribute(attribute_name)
            LOGGER.debug(f'attribute: {attribute}')
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            raise PymelLimbMultiAttributeError(str(e))
        try:
            connections = pm.listConnections(attribute, d=True, s=False)
            LOGGER.debug(f'connections: {connections}')
            return connections
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise PymelLimbMultiAttributeError(str(e))

    def get_connected_element(self, attribute_name):
        """
        :param attribute_name: attribute name to search a connection from
        :type attribute_name: str
        :return: first and unique connection found from given attribute
        :rtype: Pymel Maya Node
        :raises:
            PymelLimbMultiAttributeError: if given attribute has more than one
            node connected
        """
        LOGGER.debug(f'Getting connected_element from '
                     f'{self.pymel_limb}.{attribute_name}...')
        connections = self.get_connected_elements(attribute_name)
        LOGGER.debug(f'connections: {connections}')
        if not connections:
            LOGGER.debug(f'No connection found from attribute named: '
                           f'\'{attribute_name}\'.')
            LOGGER.debug('Returning None.')
            return None
        if len(connections) > 1:
            raise PymelLimbMultiAttributeError(f'Expected a single connection '
                                               f'in attribute named '
                                               f'\'{attribute_name}\', got '
                                               f'{len(connections)}.')
        LOGGER.debug(f'Returning connections[0]: {connections[0]}')
        return connections[0]

    @property
    def tip_joint(self):
        return self.root.pymel_limb.get_connected_element(ae.TIP_JOINT)

    @property
    def guides_grp(self):
        return self.root.pymel_limb.get_connected_element(ae.GUIDES_GRP)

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
        return self.pymel_limb.get_connected_elements(ae.GUIDES)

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
