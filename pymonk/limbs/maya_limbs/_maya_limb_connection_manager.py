import pymel.core as pm
from maya import cmds

from smks_core.maya.attributes.add import add_attr

from smks_core.pymonk.limbs.maya_limbs._maya_limb_attribute_manager import (
    _MayaLimbAttributeManager)
from smks_core.pymonk.limbs.maya_limbs.model.model_attribute import (
    ModelAttribute)
from smks_core.pymonk.limbs.maya_limbs.model.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators import(
    unlock_model)
from smks_core.pymonk.exceptions import (MissingPymelLimbAttributeError,
                                         PymelLimbMultiAttributeError)


class _MayaLimbConnectionManager(_MayaLimbAttributeManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

    def __init__(self):
        super().__init__()
        self._DELETE_ATTRIBUTES = set()
        self._SETTING_ATTRIBUTES = {Ae.LIMB_GEOMETRIES, Ae.FK_ANIMS,
                                    Ae.IK_ANIMS, Ae.MICRO_ANIMS,
                                    Ae.LEADER_ANIMS}

    @property
    def _valid_attributes(self):
        valid_attributes = set(self._DELETE_ATTRIBUTES)
        valid_attributes.update(self._SETTING_ATTRIBUTES)
        return valid_attributes

    def _get_source_attribute_for_connection(self, attribute_name, multi):
        index = None
        try:
            pymel_attr = self.get_attribute(attribute_name)
            if multi:
                index = len(pymel_attr.get())
        except MissingPymelLimbAttributeError:
            # pymel_attr = self.add_attribute(attribute_name, multi=multi)
            pymel_attr = self.add_attribute(attribute_name)
            if multi:
                index = 0
        return pymel_attr, index

    @unlock_model
    def connect_attr(self, source_attr, destination_attr, force=False,
                     lock_source=False, lock_destination=False):
        """
        Unlock PymelLimb and connect given source_attr to given destination
        attr.
        :param source_attr:
        :type source_attr: pm.Attribute, str
        :param destination_attr:
        :type destination_attr: pm.Attribute, str
        :param force:
        :type force: bool
        :param lock_source: set to True if you need the source attribute to
        be locked after performing the connection.
        :type lock_source: bool
        :param lock_destination: set to True if you need the destination
        attribute to be locked after performing the connection.
        :type lock_destination: bool
        :return:
        :rtype:
        """
        if source_attr == destination_attr:
            raise ValueError(f'Expected different attributes for source and '
                             f'destination, got: {source_attr},'
                             f' {destination_attr}.')
        try:
            source_attr = pm.PyNode(source_attr)
        except pm.MayaNodeError:
            source_attr = self.get_attribute(source_attr)

        try:
            destination_attr = pm.PyNode(destination_attr)
        except pm.MayaNodeError:
            destination_attr = self.get_attribute(destination_attr)

        attrs = (source_attr, destination_attr)
        lock_nodes = []
        lock_attrs = []
        for attr in attrs:
            node = attr.node()
            lock_node = pm.lockNode(node, q=True, lock=True)[0]
            lock_nodes.append(lock_node)
            if lock_node:
                pm.lockNode(node, lock=False)

            lock_attr = attr.get(lock=True)
            lock_attrs.append(lock_attr)
            if lock_attr:
                attr.set(lock=False)
        pm.connectAttr(source_attr, destination_attr, lock=False, force=force)

        for attr, lock_node, lock_attr in zip(attrs, lock_nodes, lock_attrs):
            node = attr.node()
            if lock_node:
                pm.lockNode(node, lock=True)
            if lock_attr:
                attr.set(lock=True)
        if lock_source:
            source_attr.set(lock=True)
        if lock_destination:
            destination_attr.set(lock=True)

    def _get_element_plug_attribute(self, element, element_plug_attribute_name):
        """
        Add an attribute
        :param element:
        :type element:
        :param element_plug_attribute_name:
        :type element_plug_attribute_name: ModelAttribute
        :return:
        :rtype: pm.Attribute
        """
        assert isinstance(element_plug_attribute_name, ModelAttribute), \
            f'Expected an AttributeModel, got: {element_plug_attribute_name} ' \
            f'of type: {type(element_plug_attribute_name)}.'
        if isinstance(element, MayaLimbModel):
            limb = self._LIMB_TYPE(element)
            element_plug_attribute = limb.add_limb_attribute(
                element_plug_attribute_name)
        else:
            element_locked = pm.lockNode(element, q=True, lock=True)
            if True in element_locked:
                pm.lockNode(element, lock=False)
            element_plug_attribute = add_attr(
                element,
                element_plug_attribute_name.attribute_type,
                element_plug_attribute_name,
                **element_plug_attribute_name.get_kwargs())
            if True in element_locked:
                pm.lockNode(element, lock=True)
        return element_plug_attribute

    def get_elements(self, attribute_name) -> list:
        """
        Args:
            attribute_name: attribute name to search connections from

        Returns:
            all connections from given attribute or None

        Raises:
            PymelLimbAttributeError: if self has no attribute named like
            attribute_name's value.
            PymelLimbMultiAttributeError: if no connection is found from given
            attribute.
        """
        try:
            attribute = self.get_attribute(attribute_name)
        except MissingPymelLimbAttributeError:
            return []
        try:
            connections = pm.listConnections(attribute, d=True, s=False)
            return connections
        except pm.MayaAttributeError:
            return []

    def get_elements_name(self, attribute_name) -> list:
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
        attr = self.get_full_attribute_name(attribute_name)
        if cmds.objExists(attr):
            return cmds.listConnections(attr, d=True, s=False)
        else:
            return []

    def get_element_name(self, attribute_name) -> str:
        connections = self.get_elements_name(attribute_name)
        if connections:
            if len(connections) > 1:
                raise PymelLimbMultiAttributeError(
                        f'Expected a single connection in attribute named'
                        f'\'{attribute_name}\', got {len(connections)}.')
            return connections[0]

    def get_element(self, attribute_name):
        """
        :param attribute_name: attribute name to search a connection from
        :type attribute_name: str
        :return: first and unique connection found from given attribute
        :rtype: Pymel Maya Node
        :raises:
            PymelLimbMultiAttributeError: if given attribute has more than one
            node connected
        """
        connections = self.get_elements(attribute_name)
        if not connections:
            return None
        if len(connections) > 1:
            raise PymelLimbMultiAttributeError(f'Expected a single connection '
                                               f'in attribute named '
                                               f'\'{attribute_name}\', got '
                                               f'{len(connections)}.')
        return connections[0]

    def _connect_element(self, element, attribute_name,
                         element_plug_attribute_name=Ae.LIMB_PART_TYPE,
                         multi=False):
        """
        Connect:
        self.model.attribute_name > element.element_plug_attribute_name.
        :param element:
        :type element:
        :param attribute_name:
        :type attribute_name: ModelAttribute
        :param element_plug_attribute_name:
        :type element_plug_attribute_name: ModelAttribute
        :param multi:
        :type multi:
        :raises
            IndexError: if multi is True, but index is None.
            PymelLimbMultiAttributeError: if pymel_attr multi state is different
            from given multi argument.
        """
        if not element:
            raise ValueError(f'Expected a Maya node element, got {element}')
        if not attribute_name:
            raise ValueError(f'Expected an attribute_name, got '
                             f'{attribute_name}')
        if not isinstance(attribute_name, ModelAttribute):
            raise ValueError(f'Expected an attribute_name of type '
                             f'ModelAttribute, got {attribute_name} of type:'
                             f'{type(attribute_name)}.')
        # source attribute (PymelLimb)
        pymel_attr, index = self._get_source_attribute_for_connection(
            attribute_name, multi)

        # destination attribute (element)
        args = (element, element_plug_attribute_name)
        try:
            existing_connections = self.get_elements(attribute_name)
            if element in existing_connections:
                message = (f'element {element} is already connected to '
                           f'{pymel_attr}. Skipping connection.')
                raise ConnectionError(message)
            element_plug_attribute = self.get_any_attribute(*args)
        except (MissingPymelLimbAttributeError, pm.MayaAttributeError):
            element_plug_attribute = self._get_element_plug_attribute(*args)

        is_multi = pm.addAttr(pymel_attr, q=True, multi=True)
        if is_multi != multi:
            non = 'non-' * is_multi
            raise PymelLimbMultiAttributeError(
                f'Cannot connect {pymel_attr} > {element_plug_attribute}.\n'
                f'({pymel_attr} is {non}multi).')
        if multi:
            if index is None:
                raise IndexError(f'Expected an index got {index}.')
            self.connect_attr(pymel_attr[index], element_plug_attribute)
        else:
            self.connect_attr(pymel_attr, element_plug_attribute)

    def connect_single_element(self, element, attribute_model,
                               element_plug_attribute_name=Ae.LIMB_PART_LABEL):
        self._connect_element(element, attribute_model,
                              element_plug_attribute_name, multi=False)

    def connect_multi_element(self, element, attribute_model,
                              element_plug_attribute_name=Ae.LIMB_PART_TYPE):
        assert attribute_model in self._valid_attributes, (
            f'{attribute_model} is not in _valid_attributes'
            f': {self._valid_attributes}.')
        self._connect_element(element, attribute_model,
                              element_plug_attribute_name, multi=True)
