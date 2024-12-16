import pymel.core as pm
from maya import cmds
from pymel.core import PyNode, Attribute

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.connections import (
    get_output_connections_from_attribute)
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import \
    disconnect_connected_elements

from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_limb_model)
from smks_core.pymonk.exceptions import (MissingLimbModelAttributeError,
                                         LimbModelMultiAttributeError)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_attributes import (
    get_element_plug_attribute, check_attribute_name)


class MayaLimbConnectionManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """
    def _get_source_attribute_for_connection(self, attribute_name, multi):
        index = None
        try:
            pymel_attr = self.limb.attribute.get(attribute_name)
            if multi:
                index = len(self.limb.attribute.get_value(attribute_name))
        except MissingLimbModelAttributeError:
            pymel_attr = self.limb.attribute.add(attribute_name)
            if multi:
                index = 0
        return pymel_attr, index

    def connect(self, source_attribute_name: str,
                destination_attribute_name: str):
        source = f'{self.limb.model}.{source_attribute_name}'
        dest = f'{self.limb.model}.{destination_attribute_name}'
        cmds.connectAttr(source, dest)

    @unlock_limb_model
    def connect_attr(self, source_attr: Attribute,
                     destination_attr: Attribute,
                     force: bool=False,
                     lock_source: bool=False,
                     lock_destination: bool=False):
        """
        Unlock limb_model and connect given source_attr to given destination
        attr.
        Args:
            source_attr:
            destination_attr:
            force:
            lock_source: set to True if you need the source attribute to be
            locked after performing the connection.
            lock_destination: set to True if you need the destination
            attribute to be locked after performing the connection.

        Returns:

        """
        if source_attr == destination_attr:
            raise ValueError(f'Expected different attributes for source and '
                             f'destination, got: {source_attr},'
                             f' {destination_attr}.')
        try:
            source_attr = pm.PyNode(source_attr)
        except pm.MayaNodeError:
            source_attr = self.limb.attribute.get(source_attr)

        try:
            destination_attr = pm.PyNode(destination_attr)
        except pm.MayaNodeError:
            destination_attr = self.limb.attribute.get(destination_attr)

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

        LOGGER.info(f'Connecting {source_attr} -> {destination_attr}, '
                    f'lock=False, force={force}')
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

    @staticmethod
    def get_element_name(attribute_name) -> str:
        connections = get_output_connections_from_attribute(attribute_name)
        if connections:
            if len(connections) > 1:
                raise LimbModelMultiAttributeError(
                        f'Expected a single connection in attribute named'
                        f'\'{attribute_name}\', got {len(connections)}.')
            return connections[0]

    def _get_destination_attribute_for_connection(
            self, attribute_name: CustomAttribute, element, pymel_attr,
            plug_name) -> Attribute:
        LOGGER.info('Getting destination attribute...')
        LOGGER.info(f'attribute_name: {attribute_name}')
        LOGGER.info(f'element: {element}')
        LOGGER.info(f'pymel_attr: {pymel_attr}')
        LOGGER.info(f'plug_name: {plug_name}')

        try:
            existing_connections = self.limb.elements.get_multi(attribute_name)
            if element in existing_connections:
                message = (f'element {element} is already connected to '
                           f'{pymel_attr}. Skipping connection.')
                raise ConnectionError(message)
            element_plug_attribute = get_pymel_attribute_instance(element,
                                                                  plug_name)
        except (MissingLimbModelAttributeError, pm.MayaAttributeError):
            element_plug_attribute = get_element_plug_attribute(element,
                                                                plug_name)

        LOGGER.info(f'element_plug_attribute: {element_plug_attribute}')
        return element_plug_attribute

    def _connect_element(
            self, element: PyNode, attribute_name: CustomAttribute,
            plug_name: CustomAttribute=None, multi: bool=None):
        """
        Connect:
        self.model.attribute_name > element.plug_name.
        Args:
            element:
            attribute_name:
            plug_name: Defaults to LimbAttribute.LIMB_PART_TYPE.
            multi: Defaults to False.

        Raises:
            IndexError: if multi is True, but index is None.
            PymelLimbMultiAttributeError: if pymel_attr multi state is
            different
            from given multi argument.

        """
        if plug_name is None:
            plug_name = LimbAttribute.LIMB_PART_TYPE

        if multi is None:
            multi = False

        if not element:
            raise ValueError(f'Expected a Maya node element, got {element}')

        check_attribute_name(attribute_name)

        # source attribute (PymelLimb)
        pymel_attr, index = self._get_source_attribute_for_connection(
            attribute_name, multi)

        # destination attribute (element)
        element_plug_attribute = self._get_destination_attribute_for_connection(
                attribute_name, element, pymel_attr, plug_name)

        is_multi = pm.addAttr(pymel_attr, q=True, multi=True)
        if is_multi != multi:
            non = 'non-' * is_multi
            raise LimbModelMultiAttributeError(
                f'Cannot connect {pymel_attr} > {element_plug_attribute}.\n'
                f'({pymel_attr} is {non}multi).')

        if multi:
            if index is None:
                raise IndexError(f'Expected an index got {index}.')
            self.connect_attr(pymel_attr[index], element_plug_attribute)
        else:
            self.connect_attr(pymel_attr, element_plug_attribute)

    def single(self, element, attribute_model,
               plug_name=LimbAttribute.LIMB_PART_LABEL):
        self._connect_element(element, attribute_model, plug_name, multi=False)

    def multi(self, element: PyNode, attribute_model: CustomAttribute,
              plug_name: CustomAttribute=LimbAttribute.LIMB_PART_TYPE):
        LOGGER.info(f'Connecting element: {element} to self.limb:'
                    f' {self.limb}...')
        LOGGER.info(f'attribute_model: {attribute_model}...')
        LOGGER.info(f'plug_name: {plug_name}...')
        self._connect_element(element, attribute_model, plug_name, multi=True)

    @unlock_limb_model
    def disconnect(self, attribute_name):
        disconnect_connected_elements(f'{self.limb.model}.{attribute_name}')
